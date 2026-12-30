---
title: "Kubernetes Ingress controller"
description: "Serve the Ingress objects of Kubernetes with Soaig: routes, certificates of cert-manager, and API keys or limits added with its plugins."
---

# Kubernetes Ingress

Since version 0.8.0, Soaig can be the Ingress controller of a Kubernetes cluster. A team publishes its API with a standard `Ingress`, in its
own namespace, without an access to the portal. The gateways serve it, with the plugins of Soaig.

This mode is off by default. When it is off, nothing more runs.

!!! warning "Do not use it with version 0.10.0"
    In this version only, the controller may fail to reach the control plane: your changes in Kubernetes then do not reach the gateways.
    Version 0.11.0 [fixes it](https://github.com/soaig-org/soaig-core/issues/243). The Helm chart 0.9.0 installs it.

## Turn it on

You need the [Helm chart](deployment.md#install-the-chart) 0.6.0 or later, with its control plane. Update every gateway to 0.8.0 first: an older one reads an
exact path as a prefix. Then add these values:

```yaml
gateway:
  ingress:
    enabled: true
  service:
    type: LoadBalancer
```

The chart starts one more pod, the controller, and creates the class `soaig`. Soaig creates the workspace `kubernetes`, which will hold these
APIs.

## Publish an API

This object sends `https://shop.example.com/orders` to the port `http` of the service `orders`:

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: orders
  namespace: shop
spec:
  ingressClassName: soaig
  tls:
    - hosts: [shop.example.com]
      secretName: shop-tls
  rules:
    - host: shop.example.com
      http:
        paths:
          - path: /orders
            pathType: Prefix
            backend:
              service:
                name: orders
                port:
                  name: http
```

```bash
kubectl --namespace shop get ingress orders       # the address of the gateways
kubectl --namespace shop describe ingress orders  # what Soaig could not serve, and why
```

| In Kubernetes | In the workspace `kubernetes` |
| --- | --- |
| The port of a service | A service, named `<namespace>.<service>.<port>`: here `shop.orders.http` |
| A path of an `Ingress` | A route, with the whole path and the host of the client kept |
| `Prefix` and `Exact` | The [`path_type`](configuration.md#which-route-takes-a-request) of the route. `ImplementationSpecific` is a prefix |
| `defaultBackend` | A route for every path that no other takes |
| A secret of `tls` | A certificate of the workspace |

The mistake of one object does not stop the others. A path whose service does not exist answers `503`.

## Add a plugin

The services and the routes only change in Kubernetes. The plugins are added in Soaig, on the workspace or on one service. For example, to ask
for an API key:

1. In the [portal](portal.md), choose the workspace `kubernetes`.
2. Open the service `shop.orders.http`, then its tab **Plugins**.
3. Add [`key-auth`](plugins/access.md#key-auth).

When the `Ingress` goes away, a service that has plugins is disabled, not removed. When the object comes back, the API still asks for its key.

If someone changes a service or a route of this workspace in the portal, the Admin API answers `409`, with the code `managed_by_kubernetes`.

## Certificates

Soaig uses the certificate of the secret named in `tls`, and follows its changes within a minute. The secret is of the type
`kubernetes.io/tls`, in the namespace of the `Ingress`.

[cert-manager](https://cert-manager.io) can ask for the certificate. The solver of its issuer needs the class of Soaig:

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    privateKeySecretRef:
      name: letsencrypt-account
    solvers:
      - http01:
          ingress:
            ingressClassName: soaig
```

Then add the annotation `cert-manager.io/cluster-issuer: letsencrypt` to the `Ingress`.

!!! warning "A key on the whole workspace blocks this check"
    The authority calls a path of your host, without any key. Put [`key-auth`](plugins/access.md#key-auth) or
    [`jwt`](plugins/access.md#jwt) on the services, not on the workspace `kubernetes`.

## Choose who may ask for what

- **Hosts**: whoever can write an `Ingress` can ask for any host. Give [a list of hosts](admin-api.md#reserve-hosts-for-a-workspace) to the
  workspace `kubernetes` to refuse the others.
- **The same address twice**: the oldest `Ingress` keeps it, and the other one gets an event.
- **Rights of the controller**: it reads the `Ingress` objects and the services of the whole cluster. It cannot list the secrets, but it can
  read one whose name it knows, and only asks for the ones that an `Ingress` names.
- **Addresses**: if you use [`SOAIG_ADMIN_ALLOWED_IPS`](settings.md#who-can-sign-in), add the ones of the pods. The controller calls the Admin
  API.

## Gateway API

The [Gateway API](https://gateway-api.sigs.k8s.io) is the successor of `Ingress`: the operator of the cluster declares a `Gateway`, and each
team its routes. Soaig serves a first version of it, off by default. You need the Helm chart 0.9.0, with Soaig 0.11.0.

First install the definitions of its standard channel in the cluster:

```bash
kubectl apply --server-side \
  -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.1/standard-install.yaml
```

Then give a name to the class, in the values of the chart:

```yaml
gateway:
  ingress:
    enabled: true
    gatewayClassName: soaig
```

This `Gateway` receives the HTTPS of the cluster, with the certificate of the secret `public-tls`. The `HTTPRoute` sends
`https://shop.example.com/orders` to the service `orders`:

```yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: public
  namespace: soaig
spec:
  gatewayClassName: soaig
  listeners:
    - name: https
      port: 443
      protocol: HTTPS
      tls:
        certificateRefs:
          - name: public-tls
      allowedRoutes:
        namespaces: { from: All }
---
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: orders
  namespace: shop
spec:
  parentRefs:
    - name: public
      namespace: soaig
  hostnames: [shop.example.com]
  rules:
    - matches:
        - path: { type: PathPrefix, value: /orders }
      backendRefs:
        - name: orders
          port: 80
```

The status of each object says what Soaig could not serve, and why:

```bash
kubectl --namespace soaig describe gateway public
kubectl --namespace shop describe httproute orders
```

!!! warning "Check the certificate in version 0.11.0"
    A `Gateway` can say that it is `Programmed` while the control plane refused its certificate. Call your API in HTTPS to be sure. The
    [fix](https://github.com/soaig-org/soaig-core/issues/234) comes with the next version.

Here is what Soaig does with each object:

| Object | What Soaig does with it |
| --- | --- |
| `GatewayClass` | Serves the ones that carry its `controllerName` |
| `Gateway` | Opens its listeners on the HTTP and HTTPS ports of the service of the gateways, with their certificates |
| `HTTPRoute` | Makes the routes: hosts, paths, methods, headers, and weights between several services. Adds, replaces or removes headers of the request, and redirects to another scheme, host or port |
| `ReferenceGrant` | Lets a route or a `Gateway` use a service or a secret of another namespace |

- **All or nothing**: timeouts, rewritten paths, regular expressions and URL parameters are not supported. An `HTTPRoute` that asks for one of
  them is refused as a whole, and its status says why.
- **One fleet**: a `Gateway` does not create gateways. All of them share the same ones and the same address, and are not isolated from each other.
- **A service that cannot work**: when a rule has several, the others take its share.
- **Before an `Ingress`**: for the same host and path, the `HTTPRoute` wins.
- **Plugins**: add them in Soaig, on the route or on the whole workspace, [as for an `Ingress`](#add-a-plugin).

The conformance is partial. Of the official tests of the profile `GATEWAY-HTTP`, version 1.7.1, the 39 core ones that ran pass. One was skipped,
`HTTPRouteMultipleGateways`, which a shared fleet cannot pass.

## When something stops

The controller only writes the configuration: the traffic never goes through it. Without the controller or the control plane, the gateways keep
serving the last configuration. The changes wait for their return.

## Come from another controller

Two controllers can run side by side: each one serves its class.

1. Install Soaig, and publish a copy of one `Ingress` with the class `soaig`.
2. Call the address of the gateways with the host of your API, and compare the answers:
   `curl --resolve shop.example.com:443:<address> https://shop.example.com/orders`.
3. Change the DNS of this host, then go on with the next one.

Soaig ignores the annotations `nginx.ingress.kubernetes.io/...`, and lists the ones that it finds in the events of the object. Look for a
[plugin](plugins.md) that does the same work, or for a field of the [service](configuration.md).

## Limits

- An `Ingress` needs `ingressClassName: soaig`, or the class of Soaig made the default one of the cluster. The old annotation
  `kubernetes.io/ingress.class` is not read.
- A wildcard such as `*.example.com` also serves `a.b.example.com`. Kubernetes only asks for the first level.
- A service of the type `ExternalName` is not served, nor a `resource` in place of a service.
- To call your API in HTTPS, give `appProtocol: https` to the port of the service. The gateways must trust its certificate.
