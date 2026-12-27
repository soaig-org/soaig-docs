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
| Identity of a gateway | A certificate that you issue | The account of its pod, given by Kubernetes |
| Install with | Docker or Helm | Helm |

!!! warning "Separate the projects with clusters"
    A gateway that names no cluster receives the whole configuration of its control plane, all workspaces included. If
    the gateway of one project must not serve the routes of another, put it in a cluster: it then only receives the
    workspaces that an administrator gave to this cluster. See [Separate the projects](#separate-the-projects).

## Central control plane

<!-- diagram: central -->

A gateway opens the connection itself, to port 8005 of the control plane. The network of a project only has to let it
out: no port to open towards the gateway.

### 1. Create the certificates

With [`soaigctl`](https://github.com/soaig-org/soaig-core/releases), on the machine of the administrator. `--host` is
the name that the gateways will call, `--data-plane` the name of one gateway:

```bash
soaigctl certs --dir certs --host soaig.example.com
soaigctl certs --dir certs --data-plane orders-1
```

| Folder | Goes to |
| --- | --- |
| `certs/control-plane` | The control plane |
| `certs/orders-1` | The gateway `orders-1`, and no other |
| `certs/authority` | Nowhere. Keep it in a safe place: its key can issue new certificates |

Certificates are valid for one year. Choose another number of days with `--days`, from 1 to 3650.

They renew themselves at half of their life, without a restart, and the authority gets ten more years before its end.
Each gateway keeps its new certificate in its volume. Three things to know:

- The folder of the control plane holds `ca.key`, the key of the authority: whoever reads it can create gateways. Without
  this file, nothing is renewed. Run the same commands before the end, and copy the new `tls.crt` and `tls.key`.
- If your installation is older than version 0.8.0, run the command of the control plane again, with the same options, copy
  its folder and restart it.
- A gateway that was stopped until its certificate ended needs a new one from you.

### 2. Start the control plane

It needs a PostgreSQL database that already exists. The containers run as user 65532, who must be able to read the
keys:

```bash
export SOAIG_DATABASE_URL='postgres://soaig:password@db.example.com:5432/soaig?sslmode=require'
export SOAIG_ADMIN_TOKEN=$(openssl rand -hex 32) # keep it
sudo chown -R 65532:65532 certs/control-plane
docker run -d --name soaig-control-plane --restart unless-stopped \
  -p 8005:8005 -p 127.0.0.1:8001:8001 \
  -e SOAIG_DATABASE_URL -e SOAIG_ADMIN_TOKEN \
  -v "$PWD/certs/control-plane:/etc/soaig/tls:ro" \
  ltoinel/soaig-control-plane:0.8.0
```

!!! warning "Keep the Admin API private"
    It speaks plain HTTP on port 8001. The command above only opens it to the machine itself. To reach it from
    elsewhere, put it behind a TLS proxy on a private network.

### 3. Start a gateway

Copy the folder `orders-1` to the machine of the gateway, then give it the address of the control plane with
`SOAIG_CONTROL_PLANE`:

```bash
sudo chown -R 65532:65532 orders-1
docker run -d --name soaig-gateway --restart unless-stopped -p 8000:8000 \
  -e SOAIG_CONTROL_PLANE=soaig.example.com:8005 \
  -v "$PWD/orders-1:/etc/soaig/tls:ro" -v soaig-state:/var/lib/soaig \
  ltoinel/soaig-gateway:0.8.0
```

The volume keeps the last configuration: the gateway can restart even when the control plane is down.

### 4. Check

On the machine of the control plane:

```bash
curl -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" http://localhost:8001/v1/data-planes
```

The answer lists `orders-1` and its state, `healthy` when it runs the last configuration. Then change the configuration with the [Admin API](admin-api.md).

### Separate the projects

A cluster is a group of gateways that serve the same workspaces. On the machine of the administrator, create the
[workspace](admin-api.md) `payments`, then declare a cluster and issue its certificate:

```bash
curl -X PUT http://localhost:8001/v1/clusters/payments \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"workspaces": ["payments"]}'
soaigctl certs --dir certs --cluster payments
```

All the gateways of the cluster share `certs/payments`. On each server of the project, give the name of the cluster to the
gateway:

```bash
sudo chown -R 65532:65532 payments
docker run -d --name soaig-gateway --restart unless-stopped -p 8000:8000 \
  -e SOAIG_CONTROL_PLANE=soaig.example.com:8005 -e SOAIG_CLUSTER=payments \
  -v "$PWD/payments:/etc/soaig/tls:ro" -v soaig-state:/var/lib/soaig \
  ltoinel/soaig-gateway:0.8.0
```

The gateway receives the content of its workspaces and nothing else. The certificate proves the name, so a project cannot
join the cluster of another. A cluster that nobody declared appears in the portal when it connects, and receives an empty
configuration.

### Refuse a stolen gateway

From version 0.5.0, you can revoke the certificate of a gateway. On the machine of the administrator, give its name, or the one of
its cluster, beside the authority of the control plane:

```bash
soaigctl certs --dir certs --revoke orders-1
```

Copy `certs/control-plane/crl.pem` to the folder `SOAIG_TLS_DIR` of every instance of the control plane. No restart is needed: the
gateway is cut off within 20 seconds, and receives nothing more.

!!! warning "It keeps what it already has"
    A stolen gateway still holds its last configuration, and can serve it. Change the keys of the consumers that it served, and
    the secrets that it had in files.

- The gateways of a cluster share their certificate: they are revoked together.
- To replace the gateway under the same name, issue a new certificate: `soaigctl certs --dir certs --data-plane orders-1`.
- With your own authority, put its list of revoked certificates (CRL, in PEM) in this file.
- With the Helm chart, the file goes in its secret: follow [Refuse a project](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#refuse-a-project).
- In Kubernetes, a gateway that proves its cluster with a service account has no certificate: delete its pod, or remove the
  account from the cluster.

### With Helm

The same chart can install the central control plane in one cluster, and the gateways of each project in theirs. Follow
[Control plane of the company](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#control-plane-of-the-company),
which has the commands for the certificates.

Each project gives the name of its [cluster](#separate-the-projects) in `gateway.cluster`. How its pods prove this name
depends on where they run:

| The project is | Its gateways prove their cluster with |
| --- | --- |
| [In another Kubernetes](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#a-project-in-another-kubernetes) | A certificate that you issue. It lasts one year, unless you choose otherwise. The pods renew it, but forget it when they are replaced: issue it again before its end |
| [In the same Kubernetes](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#a-project-in-the-same-kubernetes), in its own namespace | Their Kubernetes account, without any certificate to issue |

## In the Kubernetes cluster of the project

The [Helm chart](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig) installs both. It needs Kubernetes 1.30
or later, and a PostgreSQL database that already exists.

<!-- diagram: cluster -->

- **Everything is in one place**: the control plane, its gateways and your APIs. The project depends on no other team.
- **No certificate to issue by hand**: Kubernetes vouches for each pod. A gateway added by autoscaling joins on its own.
- **PostgreSQL is yours**: the chart uses an existing database, in the cluster or outside.
- **The Admin API stays inside**: it is a private service of the cluster.

### Install the chart

The chart 0.6.0 installs [version 0.8.0](changelog.md) of Soaig. Replace the address with the one of your database:

```bash
kubectl create namespace soaig
kubectl --namespace soaig create secret generic soaig-database \
  --from-literal=uri='postgres://user:password@host:5432/soaig'

helm install soaig oci://registry-1.docker.io/ltoinel/soaig --namespace soaig \
  --set controlPlane.database.existingSecret=soaig-database
```

Helm then prints how to reach the portal and the Admin API. The chart has more
[examples](https://github.com/soaig-org/soaig-charts/tree/main/examples): HTTPS, shared quotas and autoscaling, or a
database for a trial.

To move to a new version, save the database, then follow the [update of the chart](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#update).
Update every gateway, the ones outside the cluster too, before you install `waf`, `data-mapper` or `pricing` from the
[marketplace](marketplace.md#install-a-plugin): their versions ask for Soaig 0.7.0.

!!! warning "Keep the authority of the certificates"
    `helm uninstall` leaves the secret `soaig-authority`. Save it with the database: a later installation on the same
    database needs it.

    Save it again after an update from a chart older than 0.6.0: it gains `encryption.key`, which protects the private keys
    of the workspaces in the database.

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
