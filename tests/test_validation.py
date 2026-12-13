"""Cover snippet-expansion and YAML failures that can hide invalid manifests."""

import hashlib
import json
import unittest
from unittest.mock import patch

from scripts.validate_snippets import (
    ROOT,
    expand,
    fragment_fixture,
    load_yaml,
    merge_patch,
    read_json,
    unique_object,
    validate_envoy_bundle,
    validate_catalog,
    validate_tasks,
)


class ValidationTests(unittest.TestCase):
    """Keep escaping, mirrored defaults, and duplicate-field checks reliable."""

    def test_existing_snippets_remain_unchanged(self):
        """Protect the original prefixes, descriptions, and expansions used by existing users."""
        baseline = read_json(ROOT / "tests" / "fixtures" / "existing-snippets.json")
        snippets = read_json(ROOT / "snippets" / "yaml.json")

        for name, expected in baseline["snippets"].items():
            with self.subTest(snippet=name):
                self.assertIn(name, snippets)

                encoded = json.dumps(
                    snippets[name],
                    sort_keys=True,
                    ensure_ascii=False,
                ).encode()
                actual = hashlib.sha256(encoded).hexdigest()

                self.assertEqual(
                    actual,
                    expected,
                    "Use a new prefix instead of changing an existing snippet",
                )

    def test_schema_header_and_mirrored_name_survive_expansion(self):
        """Preserve a literal schema dollar sign and linked resource names."""
        body = [
            "# yaml-language-server: \\$schema=kubernetes",
            "name: ${1:example}",
            "label: ${1:example}",
            "$0",
        ]

        rendered = expand(body)

        self.assertEqual(
            rendered,
            "# yaml-language-server: $schema=kubernetes\nname: example\nlabel: example\n",
        )

    def test_conflicting_mirrored_defaults_fail(self):
        """Reject names that appear linked but expand to different resources."""
        with self.assertRaisesRegex(ValueError, "Conflicting defaults"):
            expand(["name: ${1:frontend}", "label: ${1:backend}", "$0"])

    def test_unescaped_schema_variable_fails(self):
        """Reject a modeline that would be parsed as invalid snippet syntax."""
        with self.assertRaisesRegex(ValueError, "unescaped"):
            expand(["# yaml-language-server: $schema=kubernetes", "$0"])

    def test_duplicate_yaml_fields_fail(self):
        """Catch fragments accidentally inserted beside an existing field."""
        with self.assertRaisesRegex(ValueError, "Duplicate YAML key"):
            load_yaml("spec:\n  replicas: 1\n  replicas: 3\n")

    def test_duplicate_json_snippet_names_fail(self):
        """Prevent one snippet from silently replacing another during loading."""
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key"):
            unique_object([("Deployment", {}), ("Deployment", {})])

    def test_patch_keeps_unknown_fields_for_schema_validation(self):
        """Ensure patch validation cannot discard an invalid field before checking."""
        base = {"spec": {"replicas": 1, "selector": {"matchLabels": {"app": "example"}}}}
        patch = {"spec": {"replicas": 2, "unknownField": True}}

        merged = merge_patch(base, patch)

        self.assertEqual(merged["spec"]["replicas"], 2)
        self.assertTrue(merged["spec"]["unknownField"])
        self.assertEqual(merged["spec"]["selector"], base["spec"]["selector"])
        self.assertEqual(base["spec"]["replicas"], 1)

    def test_new_deployments_accept_list_fragments(self):
        """Insert list fragments into the HTTP and bundled Deployment YAML."""
        snippets = read_json(ROOT / "snippets" / "yaml.json")
        by_prefix = {
            snippet["prefix"]: snippet
            for snippet in snippets.values()
            if isinstance(snippet["prefix"], str)
        }

        for prefix, index in (("k8sdeployhttp", 0), ("k8sapp", 1)):
            for fragment, field, indent in (
                ("k8senvsecret", "env", 8),
                ("k8senvfromsecret", "envFrom", 8),
                ("k8stoleration", "tolerations", 6),
            ):
                with self.subTest(snippet=prefix, fragment=fragment):
                    source = expand(by_prefix[prefix]["body"])
                    insertion = " " * indent + field + ":\n"
                    insertion += "\n".join(
                        " " * indent + line
                        for line in expand(by_prefix[fragment]["body"]).splitlines()
                    ) + "\n"
                    marker = " " * indent + (
                        "resources:" if indent == 8 else "containers:"
                    )
                    source = source.replace(marker, insertion + marker)

                    deployment = load_yaml(source)[index]
                    pod = deployment["spec"]["template"]["spec"]
                    parent = pod["containers"][0] if indent == 8 else pod

                    self.assertEqual(len(parent[field]), 1)

    def test_unknown_fragment_reports_insertion_point(self):
        """Explain how to register an otherwise valid new fragment."""
        rendered = {
            "k8sdeployminimal": [{"spec": {"template": {"spec": {"containers": [{}]}}}}],
            "k8sfoo": [{"example": True}],
        }

        with self.assertRaisesRegex(ValueError, "k8sfoo: fragment has no registered insertion point"):
            fragment_fixture("k8sfoo", rendered)

    def test_application_deployment_drift_fails(self):
        """Reject changes made only to the bundled HTTP Deployment."""
        original = read_json(ROOT / "snippets" / "yaml.json")
        snippets = json.loads(json.dumps(original))
        body = snippets["Kubernetes Application Bundle"]["body"]
        body[body.index("      terminationGracePeriodSeconds: 30")] = (
            "      terminationGracePeriodSeconds: 31"
        )

        with patch(
            "scripts.validate_snippets.read_json",
            side_effect=lambda path: snippets if path.name == "yaml.json" else read_json(path),
        ):
            with patch("scripts.validate_snippets.validate_document"):
                with self.assertRaisesRegex(ValueError, "Deployments must have matching defaults"):
                    validate_catalog("1.34.0")

    def test_companion_schema_revision_drift_fails(self):
        """Reject stale schema pins in either copyable Zed configuration."""
        tasks = read_json(ROOT / "examples" / "zed" / "tasks.json")
        settings = read_json(ROOT / "examples" / "zed" / "settings.json")

        for index, repository, revision in (
            (0, "yannh/kubernetes-json-schema", "8f3a9bddccbbf525cf0ec3580f752659011e1fa8"),
            (0, "datreeio/CRDs-catalog", "d2e317b7e8745be8edec578f8fab731be1a4a345"),
            (1, "yannh/kubernetes-json-schema", "8f3a9bddccbbf525cf0ec3580f752659011e1fa8"),
            (1, "datreeio/CRDs-catalog", "d2e317b7e8745be8edec578f8fab731be1a4a345"),
            (1, "SchemaStore/schemastore", "ed2015fa56957235dfea07aa4daf0ce63c903453"),
        ):
            with self.subTest(config=index, repository=repository):
                configurations = [tasks, settings]
                configurations[index] = json.loads(
                    json.dumps(configurations[index]).replace(revision, "stale-revision")
                )

                with patch("scripts.validate_snippets.read_json", side_effect=configurations):
                    with self.assertRaisesRegex(ValueError, "schema revision"):
                        validate_tasks()

    def envoy_bundle(self):
        """Expand the real Envoy bundle for dependency-wiring regressions."""
        snippets = read_json(ROOT / "snippets" / "yaml.json")

        return load_yaml(expand(snippets["Envoy Standalone Application"]["body"]))

    def test_envoy_bundle_rejects_wrong_config_map_reference(self):
        """Catch a proxy that mounts a different ConfigMap than the bundle creates."""
        documents = self.envoy_bundle()
        pod_spec = documents[1]["spec"]["template"]["spec"]
        pod_spec["volumes"][0]["configMap"]["name"] = "missing-config"

        with self.assertRaisesRegex(ValueError, "ConfigMap reference"):
            validate_envoy_bundle(documents)

    def test_envoy_bundle_rejects_wrong_service_port(self):
        """Catch a Service whose target never reaches the Envoy listener."""
        documents = self.envoy_bundle()
        documents[2]["spec"]["ports"][0]["targetPort"] = "missing-port"

        with self.assertRaisesRegex(ValueError, "targetPort"):
            validate_envoy_bundle(documents)


if __name__ == "__main__":
    unittest.main()
