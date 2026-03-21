# Kubernetes Snippets for Zed

The fastest way to author Kubernetes manifests in Zed. This extension provides intelligent, multi-cursor YAML snippets for common Kubernetes resources, with **zero-config schema validation** baked right in.

## Features

* **Instant Boilerplate:** Type a short prefix (like `k8s-deploy`), hit `Tab`, and generate complete, production-grade Kubernetes manifests instantly.
* **Smart Multi-Cursor:** Tabstops are mirrored. Type your application name once, and it automatically populates `metadata.name`, `matchLabels`, pod template labels, and container name simultaneously.
* **Zero-Config Linting:** Every snippet injects `# yaml-language-server: $schema=kubernetes` at the top. With Zed's built-in YAML language server you get real-time K8s schema validation, hover docs, and field autocomplete—scoped only to files that need it.
* **Production Defaults:** Snippets include security contexts, resource limits, liveness/readiness/startup probes, pod anti-affinity, rolling update strategies, and other hardened defaults out of the box.

## Usage

Open any `.yaml` or `.yml` file in Zed, type one of the prefixes below, and select it from the autocomplete menu (or hit `Tab`).

## Snippets

### Workloads

| Prefix | Resource | Highlights |
|---|---|---|
| `k8s-deploy` | Deployment | Rolling update strategy, all three probe types, pod anti-affinity, security context, resource limits |
| `k8s-statefulset`, `k8s-sts` | StatefulSet | Headless service ref, volumeClaimTemplates, ordered rolling updates, downward API env vars |
| `k8s-daemonset`, `k8s-ds` | DaemonSet | Node-critical priority, control-plane tolerations, node-name env var |
| `k8s-job` | Job | completions, parallelism, backoffLimit, ttlSecondsAfterFinished |
| `k8s-cronjob`, `k8s-cj` | CronJob | concurrencyPolicy, timeZone, startingDeadlineSeconds, history limits |

### Services & Networking

| Prefix | Resource | Highlights |
|---|---|---|
| `k8s-svc`, `k8s-svc-clusterip` | ClusterIP Service | Standard internal service |
| `k8s-svc-nodeport` | NodePort Service | externalTrafficPolicy: Local |
| `k8s-svc-lb` | LoadBalancer Service | externalTrafficPolicy: Local, source range allowlist |
| `k8s-svc-headless` | Headless Service | clusterIP: None, publishNotReadyAddresses for StatefulSets |
| `k8s-ingress`, `k8s-ing` | Ingress (NGINX + TLS) | SSL redirect, proxy timeouts, body-size annotations |
| `k8s-netpol` | NetworkPolicy | Default-deny with DNS + HTTPS egress allowlist |

### Config & Storage

| Prefix | Resource | Highlights |
|---|---|---|
| `k8s-configmap`, `k8s-cm` | ConfigMap | Key-value and multi-line file examples |
| `k8s-secret` | Secret (Opaque) | stringData — no base64 required |
| `k8s-secret-registry` | Secret (docker-registry) | Image pull secret |
| `k8s-pv` | PersistentVolume | hostPath with reclaim policy |
| `k8s-pvc` | PersistentVolumeClaim | StorageClass binding, access modes |
| `k8s-storageclass`, `k8s-sc` | StorageClass | Provisioner, reclaim policy, volume binding mode |

### RBAC

| Prefix | Resource | Highlights |
|---|---|---|
| `k8s-serviceaccount`, `k8s-sa` | ServiceAccount | automountServiceAccountToken: false |
| `k8s-role` | Role | Core API + apps group rules |
| `k8s-rolebinding` | RoleBinding | Bound to ServiceAccount subject |
| `k8s-clusterrole` | ClusterRole | Includes nonResourceURLs for /metrics, /healthz |
| `k8s-clusterrolebinding` | ClusterRoleBinding | Bound to ServiceAccount subject |

### Autoscaling & Policy

| Prefix | Resource | Highlights |
|---|---|---|
| `k8s-hpa` | HorizontalPodAutoscaler (v2) | CPU + memory metrics, scaleDown stabilization window |
| `k8s-pdb` | PodDisruptionBudget | unhealthyPodEvictionPolicy: AlwaysAllow |
| `k8s-resourcequota` | ResourceQuota | CPU, memory, pod, service, PVC limits |
| `k8s-limitrange` | LimitRange | Container + PVC types, maxLimitRequestRatio |

### Other

| Prefix | Resource | Highlights |
|---|---|---|
| `k8s-namespace`, `k8s-ns` | Namespace | metadata.name label for NetworkPolicy selectors, team/env labels |

## Contributing

Pull requests are welcome! Candidates for future snippets:

* `k8s-vpa` — VerticalPodAutoscaler
* `k8s-podsecurity` — PodSecurity admission labels on Namespace
* CRDs: ArgoCD `Application`, Istio `VirtualService` / `DestinationRule`, cert-manager `Certificate`
