"""Expand snippet defaults and validate full documents and contextual fragments."""

import argparse
import copy
import hashlib
import json
import re
import sys
import tomllib
import urllib.error
import urllib.request
from functools import cache
from pathlib import Path

import jsonschema
import yaml


ROOT = Path(__file__).resolve().parents[1]
KUBERNETES_SCHEMA_REVISION = "8f3a9bddccbbf525cf0ec3580f752659011e1fa8"
SCHEMA_ROOT = (
    "https://raw.githubusercontent.com/yannh/kubernetes-json-schema/"
    f"{KUBERNETES_SCHEMA_REVISION}"
)
SCHEMA_REVISIONS = {
    "yannh/kubernetes-json-schema": KUBERNETES_SCHEMA_REVISION,
    "datreeio/CRDs-catalog": "d2e317b7e8745be8edec578f8fab731be1a4a345",
    "SchemaStore/schemastore": "ed2015fa56957235dfea07aa4daf0ce63c903453",
}
TOKEN = re.compile(r"\\([$}\\])|\$\{(\d+):([^{}]*)\}|\$(\d+)")
MODEL = "# yaml-language-server: $schema="

CONTAINER_FIELDS = {
    "k8sprobehttp", "k8sprobetcp", "k8sprobegrpc", "k8sprobestartup",
    "k8sprobeliveness", "k8sresources", "k8ssecuritycontext",
}
POD_FIELDS = {
    "k8snodeselector", "k8snodeaffinity", "k8stopologyspread",
    "k8simagepullsecret",
}
LIST_FIELDS = {
    "k8senvsecret": "env",
    "k8senvconfigmap": "env",
    "k8senvfromsecret": "envFrom",
    "k8senvfromconfigmap": "envFrom",
}
VOLUME_TYPES = ("configmap", "secret", "pvc")


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject duplicate YAML keys instead of silently discarding earlier fields."""

    def construct_mapping(self, node, deep=False):
        """Construct one mapping while rejecting repeated field names."""
        self.flatten_mapping(node)
        mapping = {}

        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)

            if key in mapping:
                raise ValueError(f"Duplicate YAML key: {key!r}")

            mapping[key] = self.construct_object(value_node, deep=deep)

        return mapping


def unique_object(pairs):
    """Reject duplicate JSON keys in snippet definitions and task examples."""
    result = {}

    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key!r}")

        result[key] = value

    return result


def read_json(path):
    """Load JSON without accepting duplicate object properties."""
    return json.loads(path.read_text(), object_pairs_hook=unique_object)


def expand(body):
    """Expand the simple numbered tabstops and escapes used by this catalog."""
    if not isinstance(body, list) or not all(isinstance(line, str) for line in body):
        raise ValueError("Snippet body must be an array of strings")

    source = "\n".join(body)
    values = {}
    result = []
    position = 0

    for match in TOKEN.finditer(source):
        literal = source[position:match.start()]

        if "$" in literal:
            raise ValueError(f"Unsupported or unescaped snippet syntax: {literal!r}")

        result.append(literal)
        escape, index, default, bare_index = match.groups()

        if escape is not None:
            result.append(escape)
        else:
            number = int(index if index is not None else bare_index)
            value = default if default is not None else values.get(number, "")

            if number in values and values[number] != value:
                raise ValueError(f"Conflicting defaults for tabstop {number}")

            values[number] = value
            result.append(value)

        position = match.end()

    tail = source[position:]

    if "$" in tail:
        raise ValueError(f"Unsupported or unescaped snippet syntax: {tail!r}")

    if source.count("$0") != 1 or not source.endswith("$0"):
        raise ValueError("Each snippet must end with exactly one $0 tabstop")

    numbered = sorted(number for number in values if number != 0)

    if numbered != list(range(1, len(numbered) + 1)):
        raise ValueError(f"Nonconsecutive tabstops: {numbered}")

    result.append(tail)

    return "".join(result)


def load_yaml(text):
    """Parse every YAML document while preserving duplicate-key errors."""
    return list(yaml.load_all(text, Loader=UniqueKeyLoader))


@cache
def fetch_schema(url):
    """Cache immutable upstream schemas and fail if a schema cannot be fetched."""
    digest = hashlib.sha256(url.encode()).hexdigest()
    path = ROOT / ".cache" / "schemas" / f"{digest}.json"

    if not path.exists():
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "kubernetes-snippets-validator"},
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            data = response.read()

        json.loads(data)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    return read_json(path)


def core_schema_url(document, version):
    """Resolve a built-in Kubernetes resource to its strict standalone schema."""
    api_version = document["apiVersion"]
    kind = document["kind"].lower()

    if "/" in api_version:
        group, resource_version = api_version.split("/", 1)
        kind += f"-{group.split('.')[0]}-{resource_version}"

    return f"{SCHEMA_ROOT}/v{version}-standalone-strict/{kind}.json"


def validate_document(document, schema_url):
    """Validate a rendered document against the appropriate JSON Schema draft."""
    schema = fetch_schema(schema_url)
    if schema.get("$schema") == "http://json-schema.org/schema#":
        validator_type = jsonschema.Draft4Validator
    else:
        validator_type = jsonschema.validators.validator_for(schema)
    validator = validator_type(schema)
    errors = sorted(validator.iter_errors(document), key=lambda error: str(error.path))

    if errors:
        error = errors[0]
        location = ".".join(str(part) for part in error.absolute_path) or "<root>"

        raise ValueError(f"{location}: {error.message}")


def merge_patch(base, patch):
    """Merge the catalog's mapping-only strategic patch into a full fixture."""
    result = copy.deepcopy(base)

    for key, value in patch.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = merge_patch(result[key], value)
        else:
            result[key] = copy.deepcopy(value)

    return result


def fragment_fixture(prefix, rendered):
    """Place a fragment at its documented location in a real Deployment."""
    fixture = copy.deepcopy(rendered["k8sdeployminimal"][0])
    pod_spec = fixture["spec"]["template"]["spec"]
    container = pod_spec["containers"][0]
    fragment = rendered[prefix][0]

    if prefix in CONTAINER_FIELDS:
        container.update(fragment)
    elif prefix in POD_FIELDS:
        pod_spec.update(fragment)
    elif prefix in LIST_FIELDS:
        container[LIST_FIELDS[prefix]] = fragment
    elif prefix == "k8stoleration":
        pod_spec["tolerations"] = fragment
    else:
        volume_type = next(
            (
                name for name in VOLUME_TYPES
                if prefix in (f"k8svolume{name}", f"k8smount{name}")
            ),
            None,
        )

        if volume_type is None:
            raise ValueError(f"{prefix}: fragment has no registered insertion point")

        pod_spec["volumes"] = rendered[f"k8svolume{volume_type}"][0]
        container["volumeMounts"] = rendered[f"k8smount{volume_type}"][0]

    return fixture


def validate_bundle(documents):
    """Check bundle names, selectors, ports, and service-account references agree."""
    account, deployment, service = documents
    pod = deployment["spec"]["template"]
    namespace = account["metadata"]["namespace"]

    if any(document["metadata"]["namespace"] != namespace for document in documents):
        raise ValueError("Bundle resources must share a namespace")

    if pod["spec"]["serviceAccountName"] != account["metadata"]["name"]:
        raise ValueError("Bundle ServiceAccount reference does not match")

    labels = pod["metadata"]["labels"]
    selectors = [deployment["spec"]["selector"]["matchLabels"], service["spec"]["selector"]]

    for selector in selectors:
        if any(labels.get(key) != value for key, value in selector.items()):
            raise ValueError("Bundle selector does not match pod labels")

    ports = pod["spec"]["containers"][0]["ports"]

    if service["spec"]["ports"][0]["targetPort"] not in {port["name"] for port in ports}:
        raise ValueError("Bundle Service targetPort does not match a container port")


def validate_schema_revisions(text, context):
    """Reject schema URLs whose revisions differ from the catalog's shared pins."""
    for repository, revision in SCHEMA_REVISIONS.items():
        pattern = rf"https://raw\.githubusercontent\.com/{re.escape(repository)}/([^/\s\"]+)"

        for actual in re.findall(pattern, text):
            if actual != revision:
                raise ValueError(f"{context}: {repository} schema revision must be {revision}")


def validate_tasks():
    """Check the copyable Zed task configuration has unique labels and commands."""
    tasks = read_json(ROOT / "examples" / "zed" / "tasks.json")
    labels = set()

    for task in tasks:
        if not task.get("command") or task["label"] in labels:
            raise ValueError("Tasks need commands and unique labels")

        labels.add(task["label"])

        if not all(isinstance(argument, str) for argument in task.get("args", [])):
            raise ValueError(f"{task['label']}: task arguments must be strings")

    settings = read_json(ROOT / "examples" / "zed" / "settings.json")

    for name, configuration in (("tasks.json", tasks), ("settings.json", settings)):
        validate_schema_revisions(json.dumps(configuration), name)


def validate_envoy_bundle(documents):
    """Check Envoy's ConfigMap, mount, listener, and Service wiring agree."""
    config_map, deployment, service = documents
    pod = deployment["spec"]["template"]
    container = pod["spec"]["containers"][0]
    namespace = config_map["metadata"]["namespace"]

    if any(document["metadata"]["namespace"] != namespace for document in documents):
        raise ValueError("Envoy resources must share a namespace")

    volumes = pod["spec"]["volumes"]
    config_volume = next(volume for volume in volumes if "configMap" in volume)

    if config_volume["configMap"]["name"] != config_map["metadata"]["name"]:
        raise ValueError("Envoy ConfigMap reference does not match")

    mounts = container["volumeMounts"]

    if not any(
        mount["name"] == config_volume["name"] and mount["mountPath"] == "/etc/envoy"
        for mount in mounts
    ):
        raise ValueError("Envoy configuration must be mounted at /etc/envoy")

    labels = pod["metadata"]["labels"]
    selectors = [deployment["spec"]["selector"]["matchLabels"], service["spec"]["selector"]]

    for selector in selectors:
        if any(labels.get(key) != value for key, value in selector.items()):
            raise ValueError("Envoy selector does not match pod labels")

    bootstrap = load_yaml(config_map["data"]["envoy.yaml"])[0]
    listener = bootstrap["static_resources"]["listeners"][0]
    ports = container["ports"]
    target = service["spec"]["ports"][0]["targetPort"]
    target_port = next((port for port in ports if port["name"] == target), None)

    listener_port = listener["address"]["socket_address"]["port_value"]

    if target_port is None or target_port["containerPort"] != listener_port:
        raise ValueError("Envoy Service targetPort does not match the listener")


def validate_catalog(version):
    """Validate every registered snippet without skipping fragments or CRDs."""
    manifest = tomllib.loads((ROOT / "extension.toml").read_text())
    snippet_path = ROOT / manifest["snippets"]
    snippets = read_json(snippet_path)
    sources = {}
    rendered = {}

    for name, snippet in snippets.items():
        prefix = snippet["prefix"]

        if isinstance(prefix, list):
            if len(prefix) != 1:
                raise ValueError(f"{name}: Zed only uses the first prefix")

            prefix = prefix[0]

        if not re.fullmatch(r"k8s[a-z]+", prefix) or prefix in sources:
            raise ValueError(f"{name}: invalid or duplicate prefix {prefix!r}")

        if not snippet.get("description"):
            raise ValueError(f"{name}: missing description")

        try:
            source = expand(snippet["body"])
            documents = load_yaml(source)
            validate_schema_revisions(source, prefix)
        except (ValueError, yaml.YAMLError) as error:
            raise ValueError(f"{prefix}: {error}") from error

        sources[prefix] = source
        rendered[prefix] = documents

    for prefix, documents in rendered.items():
        try:
            if prefix == "k8skustomizepatch":
                # A strategic merge patch is intentionally not a full Deployment.
                fixture = merge_patch(rendered["k8sdeployminimal"][0], documents[0])
                validate_document(fixture, core_schema_url(fixture, version))
                continue

            source = sources[prefix]

            if not source.startswith(MODEL):
                fixture = fragment_fixture(prefix, rendered)
                validate_document(fixture, core_schema_url(fixture, version))
                continue

            modeline = source.splitlines()[0][len(MODEL):]

            for document in documents:
                schema_url = (
                    core_schema_url(document, version)
                    if modeline == "kubernetes"
                    else modeline
                )
                validate_document(document, schema_url)

        except (ValueError, KeyError, StopIteration) as error:
            raise ValueError(f"{prefix}: {error}") from error

    deployment = copy.deepcopy(rendered["k8sapp"][1])
    deployment["spec"]["template"]["spec"].pop("serviceAccountName", None)

    if deployment != rendered["k8sdeployhttp"][0]:
        raise ValueError("Standalone and bundled HTTP Deployments must have matching defaults")

    validate_bundle(rendered["k8sapp"])
    validate_envoy_bundle(rendered["k8senvoyapp"])

    if rendered["k8senvoyconfig"][0] != rendered["k8senvoyapp"][0]:
        raise ValueError("Standalone and bundled Envoy ConfigMaps must have matching defaults")

    validate_tasks()

    print(f"Validated {len(snippets)} snippets against Kubernetes {version} and pinned CRD/Kustomize schemas")


def main():
    """Run catalog validation and report actionable failures with a nonzero exit."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kubernetes-version", default="1.34.0")
    args = parser.parse_args()

    try:
        validate_catalog(args.kubernetes_version)
    except (ValueError, KeyError, urllib.error.URLError, yaml.YAMLError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
