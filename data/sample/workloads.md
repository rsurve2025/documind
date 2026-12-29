# Deployments
A Deployment keeps a chosen number of identical Pods running and replaces them during updates.
## Scaling a Deployment
Run kubectl scale deployment NAME --replicas=3 to change how many Pods run.
## Rolling back
Run kubectl rollout undo deployment NAME to return to the previous revision.
# Pods
A Pod is the smallest unit you can deploy. It holds one or more containers that share a network address.
