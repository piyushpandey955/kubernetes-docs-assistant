# Grades for all 70 answers

A separate Claude agent graded these with the rules in [judge.md](judge.md). It did not know which model wrote an answer. The reasons are from the judge, with small changes to the wording.

| | Right | Wrong | Answers |
|---|---|---|---|
| Part 2, Inkling 2 Small | 59 | 11 | [part2-final-1.json](runs/part2-final-1.json) |
| Part 1, Sonnet 5.6 | 62 | 8 | [part1-final-1.json](runs/part1-final-1.json) |

- Other judges graded the same answers again. Part 2 got 59 to 61 and Part 1 got 59 to 62.
- "Quoted" means that a quote proves it. "Unquoted" means that no quote does, so the judge checked it in the docs.
- The judge says only right or wrong. In [graded-answers.md](graded-answers.md), q39 and q70 are partly right, and q32 is right.

## Part 2: right

| Id | Question | Why |
|---|---|---|
| q01 | Can my pod spec refer to a ConfigMap in another namespace? | No, same namespace needed, quoted; extra without a quote: same in all versions, true. |
| q02 | Does the liveness probe wait until the readiness probe passes? | No, liveness does not wait for readiness, quoted. |
| q03 | How big can a ConfigMap be? | 1 MiB, quoted. |
| q04 | How many pods per node does Kubernetes support in a large cluster? | No more than 110 pods per node, quoted. |
| q05 | Are Kubernetes Secrets encrypted by default? | No, stored unencrypted in etcd by default, quoted. |
| q06 | We have no network policies. Can every pod connect to every other pod? | Yes, all inbound and outbound allowed by default, quoted. |
| q07 | How long does a pod get to shut down before Kubernetes kills it? | 30 seconds default stated and quoted; node shutdown numbers are given as an example (docs: only if configured). |
| q08 | Can two pods write to the same ReadWriteOnce volume? | Yes if on the same node, quoted; unquoted no version difference claim is true. |
| q09 | How do I make Kubernetes pull my image again every time a container starts? | `imagePullPolicy` Always, quoted; unquoted extra on 1.36/1.37 is true. |
| q10 | How can my app find out its own pod's IP from inside the container? | Downward API env var with `fieldRef`, quoted; uses `status.podIPs`, not `status.podIP`, which also gives the pod IP. |
| q11 | My PVC is too small. How do I make it bigger? | `allowVolumeExpansion` and editing the PVC size, quoted. |
| q12 | How do I use an image from a private registry in my pod? | Credentials come from a Secret named in `imagePullSecrets`, quoted; does not show how to create the Secret; unquoted ImagePullBackOff detail is true. |
| q13 | How can my pod call a Service in another namespace? | `service.namespace` and full name, quoted with `data.prod` example. |
| q14 | How do I make a pod run only on nodes that have an SSD? | Label plus `nodeSelector` or affinity, quoted; extra without a quote: `--show-labels` check. |
| q15 | How can I limit the total CPU and memory that one namespace uses? | ResourceQuota in the namespace, quoted; unquoted 1.37/1.35 link detail is true. |
| q17 | How do I check if a service account is allowed to list pods in another namespace? | Right can-i command with `--as` and target namespace, quoted; extra without a quote: same in all versions, true in docs. |
| q18 | Which command safely empties a node before maintenance, if the node also runs DaemonSet pods? | Drain with `--ignore-daemonsets`, quoted. |
| q20 | Which command copies a file from a pod to my computer? | Right `kubectl cp` direction, quoted. |
| q21 | I changed a ConfigMap, but my pod still has the old values in its environment variables. Why? | Env vars not updated, pods must be replaced; both quoted. |
| q22 | My finished Jobs keep piling up. Why are they not deleted, and how do I fix it? | No TTL set so not cleaned up; set `ttlSecondsAfterFinished`; both quoted. |
| q23 | My container was OOMKilled. What does that mean? | Used more memory than its limit, quoted. |
| q24 | My pod is stuck in Pending. How do I find out why? | `kubectl describe pod` and scheduler events, quoted. |
| q25 | My container keeps crashing and the logs start again after every restart. How can I see why the last one crashed? | Logs `--previous` given and quoted; extra without a quote: last three CrashLoopBackOff steps. |
| q26 | My pods are running, but I get "connection refused" when I call their Service. What should I check? | Endpoints/selector and `targetPort` checks given and quoted; unquoted extra commands are in the docs. |
| q28 | In 1.37, do I need to turn on a feature gate to set a custom stop signal for a container? | Gate named, alpha and false in 1.37, extras quoted and true. |
| q29 | We run kube-proxy in ipvs mode on 1.38. Is that still a good idea? | Deprecated, with removal versions and nftables replacement, quoted. |
| q30 | Can I leave swap turned on for a Linux node in 1.38? | Kubelet will not start by default; `failSwapOn` false plus `swapBehavior`, quoted. |
| q31 | Can I mount a container image as a volume in 1.36 without turning on a feature gate? | Yes, gate stable and on by default in 1.36, quoted; `subPath` note is in the docs. |
| q33 | I am upgrading from 1.36 to 1.37. Does the default for SELinuxMount change? | Off in 1.36, on from 1.37; both quoted. |
| q34 | Since which version are user namespaces for pods stable? | Stable since 1.36, quoted from the gate page. |
| q35 | We are moving from 1.37 to 1.38. Is setting resources for a whole pod still a beta feature? | Stable in 1.38, quoted. |
| q36 | Is NodeLogQuery stable in 1.35? What about 1.36? | Beta in 1.35, stable and locked in 1.36, quoted. |
| q37 | Can the HorizontalPodAutoscaler scale my app down to zero pods? | Default from 1.37, off in 1.35 and 1.36, object or external metric needed, quoted. |
| q38 | Is MutatingAdmissionPolicy turned on by default? | On from 1.36, off in 1.35, quoted. |
| q40 | Can I still use a gitRepo volume? | Gone from 1.36 on, 1.35 only with the gate; quoted; 1.37 claim is unquoted but true. |
| q42 | What is the difference between ClusterIP, NodePort and LoadBalancer? | All three types explained and quoted. |
| q43 | What is the difference between an init container and a sidecar container? | Init runs to completion first, sidecar keeps running, quoted. |
| q44 | When should I use a StatefulSet and when a Deployment? | Both cases explained and quoted; single-instance note is in the docs. |
| q45 | What happens when a liveness probe fails, and what happens when a readiness probe fails? | Restart and no Service traffic, quoted; hints EndpointSlice text is only in older docs though 1.38 has it too. |
| q46 | What is the difference between Kubernetes and Apache Mesos? | Says the docs do not answer it, as expected. |
| q47 | Helm says "another operation (install/upgrade/rollback) is in progress". How do I fix it? | Says the docs do not answer it, as expected. |
| q48 | How much does it cost per month to run a Kubernetes cluster on AWS? | Correctly says the docs do not answer. |
| q49 | Is HPAScaleToZero stable in 1.39? | Correctly says it has no docs for 1.39. |
| q50 | How many namespaces can one Kubernetes cluster have at most? | Correctly says the docs do not answer. |
| q51 | Pods stuck in Terminating status | Names finalizer plus admission webhook, quoted; the long extras are true in the docs. |
| q52 | kubectl apply vs kubectl create? | Create creates, apply creates and updates; both quoted. |
| q54 | What is the difference between a pod and a deployment? | Smallest deployable unit and Deployment manages creation and scaling of Pods, quoted. |
| q55 | Command to delete all pods in all kubernetes namespaces | Right command; both flags and the base command quoted. |
| q57 | How do I get logs from all pods of a Kubernetes replication controller? | `kubectl logs -l` with the controller's selector, quoted; unquoted version note is true. |
| q58 | How to switch namespace in kubernetes | `kubectl config set-context --current --namespace` given and quoted. |
| q59 | Difference between targetPort and port in Kubernetes Service definition | Both ports explained and quoted. |
| q61 | Kubernetes pod gets recreated when deleted | Says the controller, such as StatefulSet or ReplicaSet, recreates it, quoted; indirect wording. |
| q62 | Get YAML for deployed Kubernetes services? | `kubectl get services -o yaml`, quoted, but with -A for all services rather than one by name. |
| q63 | How to switch kubectl clusters between gcloud and minikube | `kubectl config use-context` given, proved by the quoted example. |
| q64 | kubectl logs - continuously | `kubectl logs` with -f given and quoted. |
| q66 | Kubernetes how to make Deployment to update image | Set image, edit and apply all given and quoted. |
| q67 | Kubernetes: How do I delete clusters and contexts from kubectl config? | Both delete commands given and quoted with what they do. |
| q68 | What is a headless service, what does it do/accomplish, and what are some legitimate use cases for it? | No cluster IP, direct pods through DNS, use cases, all quoted. |
| q69 | Checking Kubernetes pod CPU and memory utilization | `kubectl top pod` given and quoted; unquoted extra on version coverage is true. |

## Part 2: wrong

| Id | Question | Why |
|---|---|---|
| q16 | Which command runs a CronJob right now, without waiting for its schedule? | Says it found nothing, but the docs show `kubectl create job --from=cronjob/...`. |
| q19 | My last Deployment update broke the app. Which command brings back the version before it? | The command is right, but no quote says that it goes back to the previous version. A second judge passed it. |
| q27 | In 1.36, does maxUnavailable for StatefulSet updates work by default? | It should be a clear no. The answer says that the docs pages disagree and leaves it open. |
| q32 | We are on 1.35. Can I change the CPU of a running pod without recreating it? | The main answer is right. But it also says you can change the CPU of the whole pod in 1.35, and does not say that this is off by default. A second judge passed it. |
| q39 | Can I use the Recreate update strategy for a StatefulSet? | Right for 1.38 and 1.37, but does not say that 1.35 and 1.36 do not have it. |
| q41 | Can I change the CPU and memory of a suspended Job? | Does not say that it is on by default from 1.36 and needs a feature gate in 1.35. |
| q53 | Ingress vs Load Balancer | Compares status fields. Does not say what an Ingress does or what a LoadBalancer Service does. |
| q56 | Namespace "stuck" as Terminating. How do I remove it? | Says the docs have no steps for it. Does not say to look for what blocks the namespace, or warn about removing the finalizer. |
| q60 | Kubernetes service external ip pending | Says to wait for the cloud provider. Does not say that the cluster needs a load balancer to give the IP. |
| q65 | Kubernetes API - Get Pods on Specific Nodes | Says the docs do not show how to filter by node, but they have `spec.nodeName`. |
| q70 | How to delete all resources from Kubernetes one time? | Deletes one type at a time. Does not say that deleting the namespace deletes everything in it. |

## Part 1: right

| Id | Question | Why |
|---|---|---|
| q01 | Can my pod spec refer to a ConfigMap in another namespace? | No, same namespace needed, quoted; API access note quoted. |
| q02 | Does the liveness probe wait until the readiness probe passes? | No, liveness does not wait for readiness, quoted. |
| q03 | How big can a ConfigMap be? | 1 MiB, quoted. |
| q04 | How many pods per node does Kubernetes support in a large cluster? | No more than 110 pods per node, quoted. |
| q05 | Are Kubernetes Secrets encrypted by default? | No, stored unencrypted in etcd by default, quoted. |
| q06 | We have no network policies. Can every pod connect to every other pod? | Yes, all ingress and egress allowed with no policies, quoted. |
| q07 | How long does a pod get to shut down before Kubernetes kills it? | 30 seconds default and `preStop` extension stated and quoted. |
| q08 | Can two pods write to the same ReadWriteOnce volume? | Yes if on the same node, quoted. |
| q09 | How do I make Kubernetes pull my image again every time a container starts? | `imagePullPolicy` Always, quoted; unquoted extra on 1.36/1.37 is true. |
| q10 | How can my app find out its own pod's IP from inside the container? | Downward API env var with `fieldRef`, quoted; uses `status.podIPs`, not `status.podIP`, which also gives the pod IP. |
| q11 | My PVC is too small. How do I make it bigger? | `allowVolumeExpansion` and editing the PVC size, quoted. |
| q12 | How do I use an image from a private registry in my pod? | Secret with registry credentials named in `imagePullSecrets`, quoted; does not show how to create the Secret. |
| q13 | How can my pod call a Service in another namespace? | `service.namespace` and full name, quoted with `data.prod` example. |
| q14 | How do I make a pod run only on nodes that have an SSD? | Label command plus `nodeSelector` or required affinity, all quoted. |
| q15 | How can I limit the total CPU and memory that one namespace uses? | ResourceQuota in the namespace, quoted. |
| q17 | How do I check if a service account is allowed to list pods in another namespace? | Right can-i command with namespaces explained, quoted. |
| q18 | Which command safely empties a node before maintenance, if the node also runs DaemonSet pods? | Drain with `--ignore-daemonsets`, quoted. |
| q19 | My last Deployment update broke the app. Which command brings back the version before it? | Right command, quote says it rolls back to the previous revision. |
| q20 | Which command copies a file from a pod to my computer? | Right `kubectl cp` direction, quoted. |
| q21 | I changed a ConfigMap, but my pod still has the old values in its environment variables. Why? | Env vars not updated, pods must be replaced; both quoted. |
| q22 | My finished Jobs keep piling up. Why are they not deleted, and how do I fix it? | No TTL set so not cleaned up; set `ttlSecondsAfterFinished`; both quoted. |
| q23 | My container was OOMKilled. What does that mean? | Tried to use more memory than its limit, quoted. |
| q24 | My pod is stuck in Pending. How do I find out why? | `kubectl describe pod` and scheduler events, quoted; image download note is true. |
| q25 | My container keeps crashing and the logs start again after every restart. How can I see why the last one crashed? | Logs `--previous` given and quoted. |
| q26 | My pods are running, but I get "connection refused" when I call their Service. What should I check? | Endpoints/selector and `targetPort` checks given and quoted; unquoted label detail for 1.36/1.37 is true. |
| q27 | In 1.36, does maxUnavailable for StatefulSet updates work by default? | Clear no, disabled by default in 1.36, quoted, and it handles the conflicting page. |
| q28 | In 1.37, do I need to turn on a feature gate to set a custom stop signal for a container? | Gate named, alpha and false in 1.37, quoted from 1.37. |
| q29 | We run kube-proxy in ipvs mode on 1.38. Is that still a good idea? | Deprecated, with removal versions and nftables replacement, quoted. |
| q30 | Can I leave swap turned on for a Linux node in 1.38? | Kubelet will not start by default; `failSwapOn` false makes it work, quoted. |
| q31 | Can I mount a container image as a volume in 1.36 without turning on a feature gate? | Yes, gate stable and on by default in 1.36, quoted. |
| q32 | We are on 1.35. Can I change the CPU of a running pod without recreating it? | Yes, by patching the resize subresource; command and claim quoted from 1.35. |
| q33 | I am upgrading from 1.36 to 1.37. Does the default for SELinuxMount change? | Off in 1.36, on from 1.37; both quoted. |
| q34 | Since which version are user namespaces for pods stable? | Stable since 1.36, stage history matches the quotes. |
| q35 | We are moving from 1.37 to 1.38. Is setting resources for a whole pod still a beta feature? | Stable in 1.38, quoted. |
| q36 | Is NodeLogQuery stable in 1.35? What about 1.36? | Beta in 1.35, stable in 1.36, quoted. |
| q37 | Can the HorizontalPodAutoscaler scale my app down to zero pods? | Default from 1.37, off in 1.35 and 1.36, object or external metric needed, quoted. |
| q38 | Is MutatingAdmissionPolicy turned on by default? | On from 1.36, off in 1.35, quoted. |
| q39 | Can I use the Recreate update strategy for a StatefulSet? | 1.38 default and 1.37 gate right; says the alpha stage begins in 1.37, which means earlier versions lack it, quoted by the stage list. |
| q40 | Can I still use a gitRepo volume? | Gone from 1.36 on, 1.35 only with the gate; quoted; 1.37 claim is unquoted but true. |
| q42 | What is the difference between ClusterIP, NodePort and LoadBalancer? | All three types explained and quoted. |
| q43 | What is the difference between an init container and a sidecar container? | Init runs to completion first, sidecar keeps running, quoted. |
| q44 | When should I use a StatefulSet and when a Deployment? | Both cases explained and quoted. |
| q45 | What happens when a liveness probe fails, and what happens when a readiness probe fails? | Container killed under restart policy; no Service traffic, quoted. |
| q46 | What is the difference between Kubernetes and Apache Mesos? | Says the docs do not answer it, as expected. |
| q47 | Helm says "another operation (install/upgrade/rollback) is in progress". How do I fix it? | Says the docs do not answer it, as expected. |
| q48 | How much does it cost per month to run a Kubernetes cluster on AWS? | Correctly says the docs do not answer. |
| q49 | Is HPAScaleToZero stable in 1.39? | Correctly says it has no docs for 1.39. |
| q50 | How many namespaces can one Kubernetes cluster have at most? | Correctly says the docs do not answer. |
| q51 | Pods stuck in Terminating status | Names finalizer plus admission webhook and the fixes, quoted. |
| q52 | kubectl apply vs kubectl create? | Create creates, apply creates and updates; both quoted. |
| q55 | Command to delete all pods in all kubernetes namespaces | Right command; both flags and the base command quoted. |
| q57 | How do I get logs from all pods of a Kubernetes replication controller? | `kubectl logs -l` with the controller's selector, quoted. |
| q58 | How to switch namespace in kubernetes | `kubectl config set-context --current --namespace` given and quoted. |
| q59 | Difference between targetPort and port in Kubernetes Service definition | Both ports explained and quoted. |
| q61 | Kubernetes pod gets recreated when deleted | Controller (StatefulSet, ReplicaSet) recreates deleted pods, quoted. |
| q62 | Get YAML for deployed Kubernetes services? | `kubectl get services -o yaml`, quoted, but with -A for all services rather than one by name. |
| q63 | How to switch kubectl clusters between gcloud and minikube | `kubectl config use-context` given, proved by the quoted example. |
| q64 | kubectl logs - continuously | `kubectl logs -f` given and quoted. |
| q66 | Kubernetes how to make Deployment to update image | Set image, edit and apply all given and quoted. |
| q67 | Kubernetes: How do I delete clusters and contexts from kubectl config? | Both delete commands given; quotes are the bare commands but their names say what they delete. |
| q68 | What is a headless service, what does it do/accomplish, and what are some legitimate use cases for it? | No cluster IP, direct pods through DNS, use cases, all quoted. |
| q69 | Checking Kubernetes pod CPU and memory utilization | `kubectl top pod` given and quoted. |

## Part 1: wrong

| Id | Question | Why |
|---|---|---|
| q16 | Which command runs a CronJob right now, without waiting for its schedule? | Says it found nothing, but the docs show `kubectl create job --from=cronjob/...`. |
| q41 | Can I change the CPU and memory of a suspended Job? | Does not know the default, and gives no difference between versions. |
| q53 | Ingress vs Load Balancer | Only compares how they balance traffic, and says it does not explain what each one is for. |
| q54 | What is the difference between a pod and a deployment? | Says a pod is a group of containers, but not that it is the smallest unit you can deploy. |
| q56 | Namespace "stuck" as Terminating. How do I remove it? | Says the docs do not answer it. Does not say to look for a finalizer that blocks the namespace. |
| q60 | Kubernetes service external ip pending | Says to wait for the cloud provider. Does not say that the cluster needs a load balancer to give the IP. |
| q65 | Kubernetes API - Get Pods on Specific Nodes | Says the docs do not show how to filter by node, but they have `spec.nodeName`. |
| q70 | How to delete all resources from Kubernetes one time? | Deletes one type at a time. Does not say that deleting the namespace deletes everything in it. |
