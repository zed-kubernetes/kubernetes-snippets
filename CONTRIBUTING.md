# Contributing

## Local checks

Use Python 3.12 or newer:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/validate_snippets.py --kubernetes-version 1.32.0
.venv/bin/python scripts/validate_snippets.py --kubernetes-version 1.33.0
.venv/bin/python scripts/validate_snippets.py --kubernetes-version 1.34.0
```

For standalone Envoy changes, also run this check with Docker available:

```sh
.venv/bin/python -m scripts.validate_envoy
```

It extracts the bundle's bootstrap and validates it using the bundle's Envoy
image and non-root identity, with a read-only filesystem, dropped capabilities,
and container networking disabled. Docker may pull the image first. No cluster
or credentials are required. CI runs this check in a separate job.

The first schema check downloads immutable upstream schemas into
`.cache/schemas/`. Missing schemas and download failures fail the check.
Subsequent runs reuse the local cache. No cluster or credentials are required.

Core schemas come from a pinned revision of
[yannh/kubernetes-json-schema](https://github.com/yannh/kubernetes-json-schema).
Gateway and operator schemas come from a pinned revision of
[datreeio/CRDs-catalog](https://github.com/datreeio/CRDs-catalog).
Kustomization schemas come from a pinned
[SchemaStore](https://github.com/SchemaStore/schemastore) revision.
Review changes to upstream schema revisions deliberately. A CRD schema validates
structure, not whether the controller or external dependencies exist.

## Snippet conventions

- Use a unique lowercase `k8s<name>` prefix without punctuation. Existing
  snippets must keep their complete definitions, including prefixes,
  descriptions, tabstops, and bodies. Put revised behavior under a new prefix.
  `tests/fixtures/existing-snippets.json` records the 27 original definitions'
  hashes and source commit. Do not change the baseline to accommodate an edit.
- Put definitions in `snippets/yaml.json` with a description and a body array.
- Use `${1:default}` numbered placeholders with consecutive indices. Repeat the
  same placeholder and default when fields must stay linked. End with `$0`.
  The validator supports numbered placeholders, bare numbered tabstops, and
  literal escapes. Extend validation before introducing choices or nested
  placeholder syntax.
- Use the core Kubernetes modeline for complete built-in resources. In JSON,
  encode a literal dollar sign as `\\$schema` so snippet expansion preserves it.
- Give complete CRD documents a pinned, resource-specific schema modeline and
  document the required controller, API version, and referenced resources.
- Omit modelines from fragments and partial patches. State the exact insertion
  location in the description. Register new fragment prefixes and their parent
  context in `scripts/validate_snippets.py`.
- Keep examples coherent across image, UID, ports, probes, volume permissions,
  selectors, and referenced names. Avoid dependencies on undeclared identities
  or registry credentials in standalone workload defaults.
- Include resource requests, security context, and probes where appropriate.
  Keep minimal variants small and make controller-specific assumptions explicit.
- Update the README catalog and the snippet count when adding or removing entries.

Validation expands all snippets, rejects duplicate JSON/YAML keys, and checks
full resources and fragment fixtures against schemas. It also checks bundle
wiring and the copyable task configuration. The main schema check does not run a
container image. The separate Envoy check invokes configuration validation in a
container. Neither check runs a Kubernetes cluster or Zed itself.

## Check in Zed

Use `zed: install dev extension` and select this repository. In a YAML file,
check that the new prefix appears, Tab moves through fields, mirrored values
update together, and no backslash remains before `$schema` after expansion.
For fragments, check indentation inside a real manifest. Follow
[Zed's extension development guide](https://zed.dev/docs/extensions/developing-extensions).

## Companion configuration

`examples/zed/` contains optional settings that users merge into their own
projects. It is not installed automatically by the extension. Keep commands
transparent, pass paths as separate arguments, and document required tools,
context/namespace behavior, and expected exit codes.
