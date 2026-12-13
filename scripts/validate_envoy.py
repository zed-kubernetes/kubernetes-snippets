"""Validate the embedded standalone Envoy bootstrap using its actual image."""

import subprocess

from scripts.validate_snippets import ROOT, expand, load_yaml, read_json, validate_envoy_bundle


def main():
    """Render the Envoy bundle and run its bootstrap through Envoy validation mode."""
    snippets = read_json(ROOT / "snippets" / "yaml.json")
    documents = load_yaml(expand(snippets["Envoy Standalone Application"]["body"]))
    validate_envoy_bundle(documents)

    config_map, deployment, _ = documents
    container = deployment["spec"]["template"]["spec"]["containers"][0]
    security = deployment["spec"]["template"]["spec"]["securityContext"]
    path = ROOT / ".cache" / "envoy.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(config_map["data"]["envoy.yaml"])

    subprocess.run(
        [
            "docker", "run", "--rm",
            "--network", "none",
            "--user", f"{security['runAsUser']}:{security['runAsGroup']}",
            "--read-only",
            "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges",
            "--tmpfs", "/tmp:rw,noexec,nosuid",
            "--volume", f"{path}:/etc/envoy/envoy.yaml:ro",
            container["image"],
            "--mode", "validate",
            "-c", "/etc/envoy/envoy.yaml",
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
