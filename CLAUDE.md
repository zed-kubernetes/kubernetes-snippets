# CLAUDE.md

## Project
Zed editor extension providing Kubernetes manifests, YAML fragments, Kustomize,
and operator snippets with schema-aware authoring.

## Structure
- `extension.toml` — extension metadata
- `snippets/` — YAML snippet definitions
- `examples/zed/` — optional task and schema configuration for users to copy
- `scripts/validate_snippets.py` — default expansion and schema validation
- `scripts/validate_envoy.py` — native validation of the embedded Envoy bootstrap
- `tests/` — validator regression checks

## Conventions
- Snippet prefixes follow the pattern `k8s<resource>` (no hyphen — Zed treats hyphens as word boundaries in autocomplete)
- Full core-resource snippets start with `# yaml-language-server: $schema=kubernetes`
- Full CRD and Kustomize snippets use a pinned URL for the appropriate schema
- Fragments and partial patches omit the schema header and document their insertion context
- Snippets should include production-hardened defaults (resource limits, security contexts, probes where applicable)
- Use tabstops with mirrored cursors so shared values (e.g. app name) are typed once
- Preserve complete existing snippet definitions. Revised behavior requires a new prefix.
- Document prerequisites and run the checks in CONTRIBUTING.md, including the compatibility baseline.
