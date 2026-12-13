# Kubernetes tasks for Zed

These are optional, copyable project settings. Installing the snippet extension
does not install tasks, command-line tools, or project configuration.

1. Merge [tasks.json](tasks.json) into your project's `.zed/tasks.json` array.
2. Install only the tools needed by the tasks you use: `kubectl`,
   [kubeconform](https://github.com/yannh/kubeconform), Helm, or k9s.
3. Open the command palette, choose `task: spawn`, and select a Kubernetes task.

File-based tasks save the current file before reading it. Kustomize and Helm
render tasks save all files so they include changes to referenced manifests.
Paths are separate arguments, including paths containing spaces.

| Task | Input and behavior |
| --- | --- |
| Validate current manifest | Complete Kubernetes YAML. Uses strict Kubernetes 1.34 schemas and the pinned CRD catalog. Missing schemas fail validation. |
| Show current context | Displays the context selected in kubeconfig. |
| Server dry run | Sends the current manifest to the active cluster for admission validation without persisting it. Requires appropriate API permissions. |
| Diff | Compares the current manifest with the active cluster. Exit code 1 means differences were found. |
| Describe | Describes the resources named by the current manifest. |
| Follow selected workload logs | Select a resource reference such as `deployment/app-name` in the editor. Uses the kubeconfig namespace and keeps the terminal open for streaming logs. Available only when text is selected. |
| Watch rollout | A single Deployment, DaemonSet, or StatefulSet manifest. Stops after 120 seconds if the rollout is incomplete. |
| List events | Events in the current kubeconfig namespace. |
| Render Kustomize | Open `kustomization.yaml` in the base or overlay directory. Prints the rendered YAML. |
| Render Helm | Open `Chart.yaml` at the chart root. Uses the chart's default values. Prints the rendered YAML. |
| Open k9s | Starts an interactive k9s session in a new terminal tab. |

Cluster tasks use the current kubeconfig context. File-based resource operations
honor `metadata.namespace`, falling back to the kubeconfig namespace when it is
absent. The events and selected-workload logs tasks use the kubeconfig namespace,
not the editor file's namespace. Check the context before cluster operations. No task applies or
deletes resources persistently.

Validation is for rendered manifests, not fragments, patches, Kustomizations,
Helm templates, or Helm values files. Render those sources first. The app bundle
can be validated, diffed, and described as a whole. Open a single workload
manifest for rollout status. For logs, select just the resource reference, such
as `deployment/app-name`, without quotes, spaces, or a YAML comment marker.

## Schema configuration

Full core-resource snippets include the Kubernetes modeline. Gateway API and
operator snippets use immutable URLs for their own schemas. Those modelines
take precedence over filename associations. Fragment snippets deliberately
omit a modeline and inherit the surrounding document's schema.

[settings.json](settings.json) demonstrates directory-specific schema mappings
for existing files and Kustomize. Merge its `lsp` configuration into your
project's `.zed/settings.json` and adapt the glob patterns to your layout.
Avoid associating all YAML with Kubernetes, since a project may also contain
Helm values, workflows, and other configuration.

Schemas and controller versions are separate. The snippets require the named
API versions to be installed in the cluster. For example, an older External
Secrets installation may not serve `external-secrets.io/v1`. Update a schema
URL and its manifest API version together when targeting a different release.

See Zed's [tasks](https://zed.dev/docs/tasks) and
[YAML](https://zed.dev/docs/languages/yaml) documentation for configuration details.
