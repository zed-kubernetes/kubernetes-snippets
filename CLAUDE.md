# CLAUDE.md

## Project
Zed editor extension providing Kubernetes YAML snippets with zero-config schema validation.

## Structure
- `extension.toml` — extension metadata
- `snippets/` — YAML snippet definitions

## Conventions
- Snippet prefixes follow the pattern `k8s<resource>` (no hyphen — Zed treats hyphens as word boundaries in autocomplete)
- Every snippet includes `# yaml-language-server: $schema=kubernetes` as the first line
- Snippets should include production-hardened defaults (resource limits, security contexts, probes where applicable)
- Use tabstops with mirrored cursors so shared values (e.g. app name) are typed once
