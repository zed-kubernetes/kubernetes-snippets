# Kubernetes Snippets for Zed

Author Kubernetes manifests in Zed with linked tabstops, reusable YAML fragments,
Kustomize templates, and schema-aware operator resources.

## Getting started

Install **Kubernetes Snippets** from Zed's extensions panel. Open a `.yaml` or
`.yml` file, type a prefix such as `k8sdeployminimal`, and select the snippet.
Use Tab to move between fields. Shared names and labels are linked, so editing
one updates the other occurrences in the same snippet expansion.

- Start small with `k8sdeployminimal`.
- Use `k8sdeployhttp` for a detailed HTTP example with probes and security context.
- Use `k8sapp` for a complete ServiceAccount, Deployment, and Service bundle.
- Add fragments to existing manifests without generating a new resource.
- Use [current ecosystem snippets](docs/ecosystem.md) for Flux, Prometheus,
  cert-manager, Traefik, Cilium, native admission policy, and KEDA.
- Copy optional [Zed tasks and schema settings](examples/zed/README.md) for
  validation, diffs, logs, rollout checks, rendering, and k9s.

Full core-resource snippets include `# yaml-language-server: $schema=kubernetes`.
Zed's YAML language server uses that modeline for validation and completion.
Gateway API and operator resources use their own pinned schema URLs.
Fragments and partial patches omit the header.

These are editable starting points. Review image versions, paths, identities,
permissions, storage, and controller prerequisites for your environment.
Schema validation does not prove a workload will start or be reachable.

All 27 original snippets retain their exact prefixes, descriptions, tabstops,
and bodies. Revised workload examples use new prefixes so existing users keep
the same expansions.

## Workloads and complete applications

| Prefix | Resource | Highlights |
| --- | --- | --- |
| `k8sdeployminimal` | Minimal Deployment | Non-root HTTP image on 8080, resource requests, memory limit |
| `k8sdeploy` | Detailed Deployment | All three probe types, security context, rolling update, topology spread |
| `k8sdeployhttp` | HTTP Deployment | Non-root HTTP image, matching port/probes, no registry Secret dependency |
| `k8sapp` | Application bundle | ServiceAccount, detailed Deployment, and Service with matching references |
| `k8sstatefulset` | StatefulSet | Headless Service reference, PVC template, probes, downward API |
| `k8sstatefulsethttp` | HTTP StatefulSet | Non-root HTTP example, PVC template, no application ServiceAccount dependency |
| `k8sdaemonset` | DaemonSet | Rolling updates, probes, resources, node-name environment variable |
| `k8sdaemonsethttp` | HTTP DaemonSet | Non-root HTTP example without system-critical priority or control-plane tolerations |
| `k8sjob` | Job | Parallelism, backoff, deadline, TTL cleanup |
| `k8scronjob` | CronJob | Time zone, concurrency policy, deadlines, history limits |

The new `k8sdeployhttp`, `k8sstatefulsethttp`, `k8sdaemonsethttp`, and `k8sapp`
examples use `nginxinc/nginx-unprivileged:1.28-alpine`, port 8080, and `/` probe
paths. These detailed examples use UID 101 and a read-only root filesystem.
The HTTP variants include a writable `/tmp` volume. Adapt the
image, identity, ports, probes, and writable paths together when changing them.
The new standalone variants do not require an application ServiceAccount or
registry Secret. The bundle creates its own ServiceAccount and disables API
token mounting.

The original workload prefixes keep their previous image, identity, probes,
ServiceAccount references, and other defaults. The original `k8sdeploy` still
references `regcred`; `k8sserviceaccount` also retains its registry Secret
reference. Configure those dependencies when using the original examples.

Both StatefulSet variants require a matching headless Service and a suitable
StorageClass. Use `k8ssvcheadless` and customize the PVC template for your cluster.
The original `k8sdaemonset` keeps system-critical priority and control-plane
tolerations. The new `k8sdaemonsethttp` omits them.

## Reusable fragments

Fragments have no schema header and inherit the surrounding document's schema.
Insert at the indentation of the field or list item indicated below. Merge with
existing fields instead of creating duplicate `env`, `resources`, `affinity`,
`securityContext`, `volumes`, or `volumeMounts` keys.

| Prefix | Insert location | Adds |
| --- | --- | --- |
| `k8sprobehttp` | Container field | HTTP readiness probe |
| `k8sprobetcp` | Container field | TCP readiness probe |
| `k8sprobegrpc` | Container field | gRPC readiness probe on a numeric port |
| `k8sprobestartup` | Container field | HTTP startup probe |
| `k8sprobeliveness` | Container field | HTTP liveness probe |
| `k8sresources` | Container field | CPU and memory requests and limits |
| `k8ssecuritycontext` | Container field | Non-root, dropped capabilities, seccomp, read-only root filesystem |
| `k8senvsecret` | Item under `env` | One Secret key |
| `k8senvconfigmap` | Item under `env` | One ConfigMap key |
| `k8senvfromsecret` | Item under `envFrom` | All keys from a Secret |
| `k8senvfromconfigmap` | Item under `envFrom` | All keys from a ConfigMap |
| `k8svolumeconfigmap` | Item under pod `volumes` | ConfigMap volume |
| `k8smountconfigmap` | Item under container `volumeMounts` | Read-only ConfigMap mount |
| `k8svolumesecret` | Item under pod `volumes` | Secret volume |
| `k8smountsecret` | Item under container `volumeMounts` | Read-only Secret mount |
| `k8svolumepvc` | Item under pod `volumes` | PVC volume |
| `k8smountpvc` | Item under container `volumeMounts` | PVC mount |
| `k8snodeselector` | Pod spec field | Node-label selection |
| `k8snodeaffinity` | Pod spec field | Required node affinity |
| `k8stoleration` | Item under pod `tolerations` | Dedicated-node toleration |
| `k8stopologyspread` | Pod spec field | Spread matching pods across zones |
| `k8simagepullsecret` | Pod spec field | Registry Secret reference |

Pair each volume snippet with the corresponding mount snippet and use the same
volume name. Tabstops are linked within one expansion, not across separate
snippet insertions. ConfigMaps, Secrets, and PVCs referenced by fragments must
already exist or be created separately.

## Services and networking

| Prefix | Resource | Highlights |
| --- | --- | --- |
| `k8ssvc` | ClusterIP Service | Internal HTTP Service |
| `k8ssvcnodeport` | NodePort Service | Local external traffic policy |
| `k8ssvclb` | LoadBalancer Service | AWS annotation example and editable source ranges |
| `k8ssvcheadless` | Headless Service | StatefulSet discovery |
| `k8singress` | Legacy ingress-nginx Ingress | Existing prefix, TLS and controller-specific annotations |
| `k8snetpol` | NetworkPolicy | Selected ingress peers and DNS/HTTPS egress ports |
| `k8sgateway` | Gateway | HTTP listener, same-namespace routes |
| `k8shttproute` | HTTPRoute | Host/path routing to a Service |
| `k8sgrpcroute` | GRPCRoute | gRPC routing to a Service |

Gateway snippets require Gateway API CRDs serving `v1`, a compatible controller,
and an existing GatewayClass. Routes reference an existing Gateway and Service.
The GatewayClass placeholder is implementation-specific. GRPCRoute additionally
requires controller support. Gateway snippets do not install any of these.

The existing `k8singress` example targets the retired community ingress-nginx
controller and is retained for existing users. Prefer the Gateway API or Traefik
examples for new configurations. This retirement does not apply to all
NGINX-based products. See the [Kubernetes announcement](https://kubernetes.io/blog/2026/03/30/kubernetes-v1-36-sneak-peek/).
The LoadBalancer source range defaults to all IPv4 addresses and must
be narrowed if access should be restricted. NetworkPolicy enforcement requires
a compatible CNI. Its DNS and HTTPS egress rules allow those ports to any
reachable destination, not a destination allowlist.

## Config, storage, and RBAC

| Prefix | Resource |
| --- | --- |
| `k8sconfigmap` | ConfigMap |
| `k8ssecret` | Opaque Secret using `stringData` |
| `k8ssecretregistry` | Registry credentials Secret |
| `k8spv` | Node-bound `hostPath` PersistentVolume for local examples |
| `k8spvc` | PersistentVolumeClaim |
| `k8sstorageclass` | StorageClass |
| `k8sserviceaccount` | ServiceAccount with token mounting disabled |
| `k8srole` | Role |
| `k8srolebinding` | RoleBinding |
| `k8sclusterrole` | ClusterRole |
| `k8sclusterrolebinding` | ClusterRoleBinding |

Do not commit real credentials in Secret manifests. StorageClass provisioners
and parameters must match your storage driver. The `hostPath` PV example is
for a known node, not portable shared storage.

## Autoscaling and policy

| Prefix | Resource | Highlights |
| --- | --- | --- |
| `k8shpa` | HPA v2 | CPU/memory utilization, scaling behavior |
| `k8svpa` | VerticalPodAutoscaler | Recommendation mode, automatic updates disabled |
| `k8spdb` | PodDisruptionBudget | Minimum availability, unhealthy-pod eviction policy |
| `k8sresourcequota` | ResourceQuota | Compute, storage, object limits |
| `k8slimitrange` | LimitRange | Container/PVC limits and request ratios |
| `k8snamespace` | Namespace | Environment and team labels |
| `k8spodsecurity` | Namespace | Restricted Pod Security Admission pinned to v1.32 |

HPA resource metrics need a metrics provider and matching container requests.
VPA needs its CRDs and recommender. Pod Security labels select a policy version,
not the cluster's Kubernetes version. Review availability budgets against the
workload's replica count.

## Kustomize

| Prefix | File | Highlights |
| --- | --- | --- |
| `k8skustomization` | Base `kustomization.yaml` | Resource list and image override |
| `k8skustomizeoverlay` | Overlay `kustomization.yaml` | Base, namespace, name prefix, image override, targeted patch |
| `k8skustomizepatch` | `deployment-patch.yaml` | Partial Deployment with replica override |

Create the referenced files and keep the patch's target name consistent with
the base Deployment. Run the Kustomize task from a file in the base or overlay
directory. Patches are partial resources and should be validated after rendering.

## Operator resources

| Prefix | API | Prerequisites |
| --- | --- | --- |
| `k8scertificate` | cert-manager `Certificate` v1 | cert-manager and an existing namespaced Issuer |
| `k8sservicemonitor` | Prometheus `ServiceMonitor` v1 | Prometheus Operator, matching discovery labels, Service with named metrics port |
| `k8sargocdapp` | Argo CD `Application` v1alpha1 | Argo CD, repository access, project/destination permissions |
| `k8sexternalsecret` | External Secrets `ExternalSecret` v1 | Controller and a configured namespaced SecretStore |
| `k8svirtualservice` | Istio `VirtualService` v1 | Istio sidecar mesh and an existing backend Service |
| `k8sdestinationrule` | Istio `DestinationRule` v1 | Istio sidecar mesh and an existing backend Service |

Argo CD sync is manual by default. The examples do not install controllers,
create external credentials, or grant repository access. Use schema URLs that
match the API versions served by your installed controllers.

The Istio snippets use `networking.istio.io/v1` and target sidecar mode.
`k8svirtualservice` routes mesh HTTP traffic to a Service, and
`k8sdestinationrule` configures least-request load balancing for that same host.
Use the same application name and namespace in both expansions. The port is the
Service port, not the container port. Adjust `svc.cluster.local` for clusters
with a different DNS domain. No ingress Gateway, traffic subset, TLS override,
or automatic retry policy is assumed. These templates are not intended for
ambient mode, where traffic management support differs.

See Istio's [VirtualService reference](https://istio.io/latest/docs/reference/config/networking/virtual-service/)
and [DestinationRule reference](https://istio.io/latest/docs/reference/config/networking/destination-rule/).

## Envoy

| Prefix | Resource | Highlights |
| --- | --- | --- |
| `k8senvoygatewayclass` | GatewayClass v1 | Envoy Gateway controller and namespaced EnvoyProxy reference |
| `k8senvoyproxy` | EnvoyProxy v1alpha1 | Managed proxy replicas and container resources |
| `k8senvoyclientpolicy` | ClientTrafficPolicy v1alpha1 | Downstream HTTP idle and header-receive timeouts |
| `k8senvoybackendpolicy` | BackendTrafficPolicy v1alpha1 | Backend connect and HTTP request timeouts |
| `k8senvoysecuritypolicy` | SecurityPolicy v1alpha1 | Explicit CORS origin/methods, credentials disabled |
| `k8senvoyconfig` | ConfigMap | Standalone Envoy v3 HTTP bootstrap |
| `k8senvoyapp` | ConfigMap, Deployment, Service | Complete standalone proxy with resources and security context |
| `k8senvoyfilter` | Istio EnvoyFilter v1alpha3 | Workload-scoped inbound HTTP connection-manager idle timeout |

### Envoy Gateway

Install Envoy Gateway and its Gateway API/Envoy Gateway CRDs first. The extension
resources use `gateway.envoyproxy.io/v1alpha1`; check that your installed release
serves these APIs and supports the selected fields.

Use `k8senvoyproxy` and `k8senvoygatewayclass` with matching EnvoyProxy names and
namespaces. The defaults place EnvoyProxy in `envoy-gateway-system`, which must
already exist. Then use `k8sgateway` with `gatewayClassName: envoy` and attach
`k8shttproute` or `k8sgrpcroute` as appropriate. GatewayClass parameters apply to
all Gateways using that class. For per-Gateway customization, use the Gateway
infrastructure reference supported by your Gateway API and controller versions.

The client policy targets `app-name-gateway`. Backend and security policies
target the `app-name` HTTPRoute. Keep each policy in its target's namespace.
Timeout values are editable examples, especially for streaming traffic.
The CORS example allows browser access from one origin and does not configure
authentication or authorization.

See Envoy Gateway's [proxy customization](https://gateway.envoyproxy.io/docs/tasks/operations/customize-envoyproxy/)
and [extension API reference](https://gateway.envoyproxy.io/docs/api/extension_types/).

### Standalone Envoy

`k8senvoyapp` runs `envoyproxy/envoy:v1.40.0` as UID/GID 101, with a read-only root
filesystem, dropped capabilities, no API token, a mounted ConfigMap, and writable
`/tmp`. Its ClusterIP Service exposes port 80 to the proxy listener on 10000.
The admin interface binds to loopback port 9901 and is not exposed by the Service.
Readiness checks whether the proxy listener accepts TCP connections, not whether
the backend is healthy.

Create the backend Service separately, for example with `k8sapp`. The default
upstream is `app-name.default.svc.cluster.local:80`. The proxy's own Service is
`app-name-envoy`, so it has a separate selector and name. Update the backend
host, port, DNS suffix, and HTTP timeout for your application. This bootstrap
uses plaintext HTTP upstream and downstream; TLS requires additional Envoy
configuration. `k8senvoyconfig` provides just the same bootstrap ConfigMap for
an existing Envoy deployment. ConfigMap changes require a proxy restart to load.

CI extracts the embedded bootstrap and runs Envoy's native validation mode with
the bundle's image and non-root user. This checks configuration without starting
listeners or connecting to a backend. See Envoy's
[static configuration guide](https://www.envoyproxy.io/docs/envoy/v1.40.0/start/quick-start/configuration-static).

### Istio EnvoyFilter

`k8senvoyfilter` requires Istio sidecars and selects pods labeled `app: app-name`
in the resource's namespace. It patches an existing inbound HTTP connection
manager, so the selected workload must actually have a matching HTTP listener.
EnvoyFilter is tied to Istio's bundled Envoy version. Prefer higher-level Istio
APIs when they expose the setting you need, and recheck patches when upgrading
Istio. The standalone Envoy bootstrap check does not validate Istio's generated
proxy configuration. See the [EnvoyFilter reference](https://istio.io/latest/docs/reference/config/networking/envoy-filter/).

## Additional ecosystem coverage

| Area | Prefixes |
| --- | --- |
| Flux Git reconciliation | `k8sfluxgitrepository`, `k8sfluxkustomization` |
| Flux OCI Helm releases | `k8sfluxocirepository`, `k8sfluxhelmrelease` |
| Prometheus scraping and alerts | `k8spodmonitor`, `k8sprometheusrule` |
| Certificate issuers | `k8sissuer`, `k8sclusterissuer` |
| Traefik routing | `k8straefikingressroute`, `k8straefikmiddleware` |
| Cilium network policy | `k8sciliumnetworkpolicy` |
| Native admission policy | `k8svalidatingadmissionpolicy`, `k8svalidatingadmissionpolicybinding` |
| KEDA event-driven scaling | `k8skedascaledobject`, `k8skedatriggerauthentication` |

See [ecosystem prerequisites and examples](docs/ecosystem.md) before using these
resources. The snippets configure installed components and do not install
controllers, create cloud identities, or provision external services.

## Validation and contributing

CI expands all 91 snippets, checks mirrored tabstops and duplicate keys, and
validates Kubernetes documents against strict schemas for **1.32, 1.33, and
1.34**. Fragments are inserted into Deployment fixtures. Operator and Gateway
resources use pinned CRD schemas, and Kustomizations use a pinned SchemaStore
schema. Application bundles also check resource wiring. A separate CI job
validates the embedded standalone Envoy bootstrap with its Envoy image.
A compatibility check protects the complete definitions of the 27 original
snippets against a recorded baseline.

These are schema compatibility checks, not cluster deployment or Zed UI tests.
See [CONTRIBUTING.md](CONTRIBUTING.md) for local commands and snippet conventions.
