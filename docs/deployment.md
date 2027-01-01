---
title: "Central or in-cluster control plane"
description: "Two ways to deploy Soaig: one control plane for the company, or one in the Kubernetes cluster of each project. How to choose and set up."
---

# Where to run the control plane

Gateways always run close to your APIs. The control plane can be shared by the company, or live with one project. In
both cases, your traffic never goes through it.

!!! warning "Not ready for production before version 1.0"
    Versions before 1.0 are there to try Soaig. See the [roadmap](roadmap.md).

## Choose

| | Central control plane | In the cluster of the project |
| --- | --- | --- |
| Who runs it | One platform team | The team of the project |
| Gateways | In several places, clusters or servers | In the same cluster |
| Configuration | The same one on every gateway, or by cluster of gateways | Its own |
| To maintain | One control plane and one PostgreSQL | One of each per project |
| Identity of a gateway | A token that you give it once | The account of its pod, given by Kubernetes |
| Install with | Docker or Helm | Helm |

!!! warning "Separate the projects with clusters"
    A gateway that names no cluster receives the whole configuration of its control plane, all workspaces included. If
    the gateway of one project must not serve the routes of another, put it in a cluster: it then only receives the
    workspaces that an administrator gave to this cluster. See [Separate the projects](#separate-the-projects).

## Central control plane

<!-- diagram: central -->

A gateway opens the connection itself, to port 8005 of the control plane. The network of a project only has to let it
out: no port to open towards the gateway.

### 1. Start the control plane

It needs a PostgreSQL database that already exists:

```bash
export SOAIG_DATABASE_URL='postgres://soaig:password@db.example.com:5432/soaig?sslmode=require'
export SOAIG_ADMIN_TOKEN=$(openssl rand -hex 32) # keep it
docker run -d --name soaig-control-plane --restart unless-stopped \
  --read-only --cap-drop ALL --security-opt no-new-privileges \
  -p 8005:8005 -p 127.0.0.1:8001:8001 \
  -e SOAIG_DATABASE_URL -e SOAIG_ADMIN_TOKEN \
  -v soaig-keys:/etc/soaig/tls \
  ghcr.io/soaig-org/soaig-control-plane:0.12.0
```

At its first start, it creates the keys of the installation in the volume `soaig-keys`. Save this volume with the database, always
together: a control plane that lost its keys refuses to start, because new ones would cut off every gateway.

!!! warning "Keep the Admin API private"
    It speaks plain HTTP on port 8001. The command above only opens it to the machine itself. To reach it from
    elsewhere, put it behind a TLS proxy on a private network. Keep the port 8005 on your private network too: a client without
    a certificate can only ask to join there, with a token.

### 2. Start a gateway

On the machine of the control plane, [`soaigctl`](https://github.com/soaig-org/soaig-core/releases) gives a token to the gateway
`orders-1`. It works once, for an hour:

```bash
export SOAIG_ADMIN_URL=http://localhost:8001 SOAIG_ADMIN_TOKEN=...
soaigctl join-token orders-1
```

On the machine of the gateway, give this token and the address of the control plane:

```bash
docker run -d --name soaig-gateway --restart unless-stopped -p 8000:8000 \
  --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
  -e SOAIG_CONTROL_PLANE=soaig.example.com:8005 \
  -e SOAIG_JOIN_TOKEN=soaig_join_... \
  -v soaig-state:/var/lib/soaig \
  ghcr.io/soaig-org/soaig-gateway:0.12.0
```

The gateway obtains its certificate and renews it on its own. The volume keeps it with the last configuration: the gateway can restart
even when the control plane is down. It needs a new token if it loses this volume, or if it stays stopped until its certificate ends.

### 3. Check

On the machine of the control plane:

```bash
curl -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" http://localhost:8001/v1/data-planes
```

The answer lists `orders-1` and its state, `healthy` when it runs the last configuration. Then change the configuration with the [Admin API](admin-api.md).

### Separate the projects

A cluster is a group of gateways that serve the same workspaces. Create the [workspace](admin-api.md) `payments`, then declare a
cluster and create its token:

```bash
curl -X PUT http://localhost:8001/v1/clusters/payments \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"workspaces": ["payments"]}'
soaigctl join-token --cluster payments --days 90 payments-2026
```

Every gateway of the cluster starts with this same token, with the command of the step 2. The token works for 90 days here. To revoke
it before, call `DELETE /v1/join-tokens/payments-2026`: the gateways that already joined stay.

A gateway receives the content of the workspaces of its cluster and nothing else. The token gives the cluster, so a project cannot join
the one of another.

### Refuse a stolen gateway

Give its name, as the list of the step 3 shows it:

```bash
soaigctl remove-gateway orders-1
```

The gateway is cut off within 20 seconds, and receives nothing more. To replace it under the same name, give a new token to the new
one.

!!! warning "It keeps what it already has"
    A stolen gateway still holds its last configuration, and can serve it. Change the keys of the consumers that it served, and
    the secrets that it had in files.

In Kubernetes, a gateway that proves its cluster with a service account has no certificate: delete its pod, or remove the account from
the cluster.

### Change the signing key

The control plane signs every configuration with the key of `signing.key`, and a gateway refuses what no key that it trusts has signed. Since
version 0.10.0, you can change this key while the gateways serve.

!!! warning "Update every gateway to 0.13.0 first"
    An older gateway does not learn the new key. It then refuses every new configuration, and keeps the one that it has.

1. Save the volume `soaig-keys`. Then add a new key, and restart the control plane:

    ```bash
    docker run --rm -v soaig-keys:/keys --entrypoint soaigctl \
      ghcr.io/soaig-org/soaig-gateway:0.13.0 rotate-signing-key /keys/signing.key
    docker restart soaig-control-plane
    ```

2. Wait until the [portal](portal.md#follow-the-traffic) shows every gateway online, without error. They learned the new key by themselves.

3. Remove the previous key, and restart the control plane again:

    ```bash
    docker run --rm -v soaig-keys:/keys --entrypoint soaigctl \
      ghcr.io/soaig-org/soaig-gateway:0.13.0 rotate-signing-key --finish /keys/signing.key
    docker restart soaig-control-plane
    ```

A gateway that is away at step 2 learns the key when it comes back, as long as the previous one is still there. After step 3, stop it for a
minute, then start it with an empty volume and a new token.

With several control planes, with your own files or in Kubernetes, there is a file to copy: follow [the
steps](https://github.com/soaig-org/soaig-core/blob/v0.12.0/docs/protocol.md#files).

### With files instead of tokens

You can also issue the certificates yourself, on another machine, and copy them:

```bash
soaigctl certs --dir certs --host soaig.example.com
soaigctl certs --dir certs --data-plane orders-1
soaigctl certs --dir certs --cluster payments
```

| Folder | Goes to |
| --- | --- |
| `certs/control-plane` | The control plane, in `/etc/soaig/tls` |
| `certs/orders-1` | The gateway `orders-1`, and no other, in `/etc/soaig/tls` |
| `certs/payments` | All the gateways of the cluster `payments`, with `SOAIG_CLUSTER=payments` |
| `certs/authority` | Nowhere. Keep it in a safe place: its key can issue new certificates |

- They last one year, or the number of days given with `--days`, and renew themselves like the others. The folder of the control plane
  needs `ca.key` for that: whoever reads it can create gateways.
- The containers run as user 65532, who must be able to read these files: `sudo chown -R 65532:65532 orders-1`.
- If your installation is older than version 0.8.0, run the first command again, copy the folder of the control plane and restart it: it
  then renews the certificates.
- To refuse a certificate that several gateways share, run `soaigctl certs --dir certs --revoke payments`, then copy
  `certs/control-plane/crl.pem` to the folder of the control plane. No restart is needed.
- With your own authority, put its list of revoked certificates (CRL, in PEM) in this file.
- With the Helm chart, the file goes in its secret: follow [Refuse a project](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#refuse-a-project).

### With Helm

The same chart can install the central control plane in one cluster, and the gateways of each project in theirs. Follow
[Control plane of the company](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#control-plane-of-the-company),
which has every command.

Each project has its [cluster](#separate-the-projects). How its gateways prove that they belong to it depends on where they run:

| The project is | Its gateways prove their cluster with |
| --- | --- |
| [In another Kubernetes](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#a-project-in-another-kubernetes) | A token, from the button **Add a gateway** of the portal or from `soaigctl join-token --cluster`. A new pod needs it too: replace it before its end, a year at most. They can also share [a certificate](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#with-a-certificate-instead-of-a-token) |
| [In the same Kubernetes](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#a-project-in-the-same-kubernetes), in its own namespace | Their Kubernetes account, with the name of the cluster in `gateway.cluster`. Nothing to issue |

## In the Kubernetes cluster of the project

The [Helm chart](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig) installs both. It needs Kubernetes 1.30
or later, and a PostgreSQL database that already exists, except for a trial.

<!-- diagram: cluster -->

- **Everything is in one place**: the control plane, its gateways and your APIs. The project depends on no other team.
- **No certificate to issue by hand**: Kubernetes vouches for each pod. A gateway added by autoscaling joins on its own.
- **PostgreSQL is yours**: the chart uses an existing database, in the cluster or outside.
- **The Admin API stays inside**: it is a private service of the cluster.

### Try it

One command installs Soaig with a PostgreSQL that has a disk, but no backup and no replica:

```bash
helm install soaig oci://ghcr.io/soaig-org/charts/soaig --namespace soaig --create-namespace \
  --set controlPlane.database.trial=true
```

Helm then prints how to open the portal, and the command that gives the link of the first administrator. To delete the trial with its data:

```bash
helm uninstall soaig --namespace soaig
kubectl delete namespace soaig
```

### Install the chart

For a real installation, use your own database. The chart 0.10.0 installs [version 0.12.0](changelog.md) of Soaig. Replace the address with the one of your database:

```bash
kubectl create namespace soaig
kubectl --namespace soaig create secret generic soaig-database \
  --from-literal=uri='postgres://user:password@host:5432/soaig'

helm install soaig oci://ghcr.io/soaig-org/charts/soaig --namespace soaig \
  --set controlPlane.database.existingSecret=soaig-database
```

Helm prints the same commands. The chart has more
[examples](https://github.com/soaig-org/soaig-charts/tree/main/examples): HTTPS, shared quotas and autoscaling.

To move to a new version, save the database, then follow the [update of the chart](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#update).
Update every gateway, the ones outside the cluster too, before you [use what is new](operations.md#update) or
install a plugin that [asks for a newer version](marketplace.md#install-a-plugin).

!!! warning "Keep the authority of the certificates"
    `helm uninstall` leaves the secret `soaig-authority`. Save it with the database: a later installation on the same
    database needs it.

    Save it again after an update from a chart older than 0.6.0: it gains `encryption.key`, which protects the private keys
    of the workspaces in the database.

### Update to the chart 0.10.0

[23 plugins](marketplace.md#install-the-plugins-that-an-update-takes-away), such as `waf` and `oidc`, are no longer in the image of the
gateway. **Before** `helm upgrade`, this command installs the ones that you use. It needs the chart 0.9.0:

```bash
kubectl --namespace soaig run soaig-plugins --rm --attach --restart Never \
  --image ghcr.io/soaig-org/soaig-gateway:0.12.0 --overrides '{"spec": {"containers": [{
    "name": "soaig-plugins", "image": "ghcr.io/soaig-org/soaig-gateway:0.12.0",
    "command": ["soaigctl", "plugin", "missing", "--install"],
    "env": [{"name": "SOAIG_ADMIN_URL", "value": "http://soaig-admin:8001"},
      {"name": "SOAIG_ADMIN_TOKEN", "valueFrom": {"secretKeyRef": {"name": "soaig-admin", "key": "token"}}}]}]}}'
```

If you forgot it, do not delete the former gateways: they keep serving. Run the command, and the update ends on its own.

The chart is now on `ghcr.io`. Docker Hub keeps the versions up to 0.9.0, and gets no new one.

### Sign in with the accounts of your company

Put what your OpenID Connect provider gave you in a secret, then add these values. The rest is in
[Single sign-on](admin-api.md#single-sign-on):

```bash
kubectl --namespace soaig create secret generic soaig-oidc \
  --from-literal=client-id=soaig --from-file=client-secret=client-secret.txt
```

```yaml
controlPlane:
  oidc:
    existingSecret: soaig-oidc
  settings:
    SOAIG_OIDC_ISSUER: https://login.example.com
    SOAIG_PUBLIC_URL: https://soaig.example.com
```

### Give the gateway the keys of other services

The [`llm-proxy`](plugins/ai.md#llm-proxy) and [`upstream-auth`](plugins/access.md#upstream-auth) plugins read them in one Kubernetes secret per workspace. Here, the key `openai` of
the secret `llm-keys` gives `secret: openai` to the plugins of the workspace `default`:

```yaml
gateway:
  secrets:
    default: llm-keys
```

### Without control plane

Without PostgreSQL nor control plane, a gateway can also run alone on a file: see
[Quick start](getting-started.md).
