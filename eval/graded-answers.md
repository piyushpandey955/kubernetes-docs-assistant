# 20 graded answers

Part 2 answers, picked at random from the 70. I graded them myself. Claude wrote a first draft of the grades, then I read all 20 answers and changed q32, q39 and q70. 18 are right and 2 are partly right. Only the 18 count as right. The full answers and quotes are in `eval/runs/part2-final-1.json`.

| Id | Question | Grade | Why |
|---|---|---|---|
| q25 | My container keeps crashing and the logs start again after every restart. How can I see why the last one crashed? | Right | Gives `kubectl logs --previous`, which shows the log of the crashed container, and quotes it. |
| q32 | We are on 1.35. Can I change the CPU of a running pod without recreating it? | Right | Says yes and gives the right command, with quotes. It also mentions changing the CPU of the whole pod, which is off by default in 1.35, but the question was not about that. |
| q22 | My finished Jobs keep piling up. Why are they not deleted, and how do I fix it? | Right | Says why finished Jobs stay (no TTL is set) and how to fix it (`ttlSecondsAfterFinished`). Both are quoted. |
| q59 | Difference between targetPort and port in Kubernetes Service definition | Right | `port` is on the Service and `targetPort` is on the pod. Both are quoted. |
| q70 | How to delete all resources from Kubernetes one time? | **Partly right** | The command is right, but it deletes one type at a time. It misses that deleting a namespace deletes everything in it. |
| q14 | How do I make a pod run only on nodes that have an SSD? | Right | Label the nodes, then use `nodeSelector` or node affinity. Both steps are quoted. |
| q29 | We run kube-proxy in ipvs mode on 1.38. Is that still a good idea? | Right | Says no, ipvs is deprecated, and names nftables as the replacement. Quoted. |
| q68 | What is a headless service, what does it do/accomplish, and what are some legitimate use cases for it? | Right | Covers what it is, what it does and when to use it. Too long, but correct. |
| q51 | Pods stuck in Terminating status | Right | The first sentence gives the main cause in the docs: a finalizer that a webhook blocks. Much of the rest is not needed. |
| q36 | Is NodeLogQuery stable in 1.35? What about 1.36? | Right | Beta in 1.35 and stable in 1.36. Each has a quote from its own version. |
| q54 | What is the difference between a pod and a deployment? | Right | A pod is the smallest unit, and a Deployment creates and scales pods. The extra details about the template are not needed. |
| q50 | How many namespaces can one Kubernetes cluster have at most? | Right | The docs give no limit for namespaces, and it says it found no answer. |
| q39 | Can I use the Recreate update strategy for a StatefulSet? | **Partly right** | Right for 1.38 and 1.37, but does not say that 1.35 and 1.36 do not have it. |
| q30 | Can I leave swap turned on for a Linux node in 1.38? | Right | Not with the default settings, and it shows what to set. Both are quoted. |
| q23 | My container was OOMKilled. What does that mean? | Right | The container used more memory than its limit. Quoted. |
| q48 | How much does it cost per month to run a Kubernetes cluster on AWS? | Right | The docs have no AWS prices, and it says it found no answer. |
| q42 | What is the difference between ClusterIP, NodePort and LoadBalancer? | Right | Explains all three types correctly, with quotes. |
| q17 | How do I check if a service account is allowed to list pods in another namespace? | Right | Gives the exact `kubectl auth can-i` command from the docs, with both namespaces. |
| q63 | How to switch kubectl clusters between gcloud and minikube | Right | Gives `kubectl config use-context` and says that the docs do not cover gcloud. The answer could be clearer. |
| q46 | What is the difference between Kubernetes and Apache Mesos? | Right | The docs do not compare the two, and it says it found no answer. |
