---
title: "Internal certificates, renewed with ACME"
description: "Encrypt the traffic between the gateways and your APIs: Soaig signs the certificates of your servers, which renew them alone with ACME."
---

# Internal certificates, renewed by your servers

The gateways can call your APIs in HTTPS without a public certificate, and without an authority to run yourself. From version 0.13.0, the
control plane signs the certificates of your servers. nginx, Caddy or Certbot asks for the first one, then for the next ones, with
[ACME](https://www.rfc-editor.org/rfc/rfc8555), the protocol of Let's Encrypt. Nobody copies a file any more.

<!-- diagram: internal-certificates -->

- **Nothing to open.** The control plane never calls your server, and needs no DNS record: a secret takes the place of the ACME challenge.
- **The private key stays on the server.** Only the certificate request leaves it.
- **Each server only gets its own name.** Its secret opens certificates for the host of one service, and nothing else.
- **Each workspace has its own authority.** A team cannot pass for the services of another one.

## Turn it on

### 1. Open the control plane in HTTPS

ACME only works in HTTPS. Set [`SOAIG_ADMIN_TLS_LISTEN`](settings.md) to `:8443` on the control plane, or put it behind a proxy with
HTTPS that keeps the host. Your servers must reach this address, also through
[`SOAIG_ADMIN_ALLOWED_IPS`](settings.md) if you use it.

With `SOAIG_ADMIN_TLS_LISTEN`, copy `ca.crt` from the keys of the control plane to each server, so that it trusts this address. This file
is not secret. Call the control plane by a name of its certificate: `soaig-control-plane` when it created its keys itself.

### 2. Give the access to a service

In the portal, open the tab **Certificates** of the workspace. An administrator creates the authority of the servers, then an editor
chooses **Renew automatically** and the service. The portal shows the configuration to copy, for nginx, Caddy and Certbot.

With the Admin API, in HTTPS or on localhost:

```bash
workspace=http://localhost:8001/v1/workspaces/default
curl -X POST $workspace/server-authority -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d '{}'
curl -X POST $workspace/server-renewals -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"service": "orders"}'
```

The answer has the path of the `directory`, the `key_id` and the `secret`. The secret is not shown again.

### 3. Set up the server

???+ example "nginx"

    ```nginx
    # In the block http, with the module ngx_http_acme_module
    resolver 10.0.0.2;
    acme_issuer soaig {
        uri https://soaig-control-plane:8443/acme/default/orders/directory;
        external_account_key KEY_ID /etc/soaig/orders.secret;
        ssl_trusted_certificate /etc/soaig/ca.crt;
        state_path /var/cache/nginx/acme-soaig;
        accept_terms_of_service;
    }
    acme_shared_zone zone=ngx_acme_shared:1M;

    server {
        listen 443 ssl;
        server_name orders.internal;
        acme_certificate soaig;
        ssl_certificate       $acme_certificate;
        ssl_certificate_key   $acme_certificate_key;
        ssl_certificate_cache max=2;
    }
    ```

    The file `orders.secret` holds the secret, alone. `resolver` is your DNS server. The module
    [ngx_http_acme_module](https://nginx.org/en/docs/http/ngx_http_acme_module.html) comes with the official image of nginx.

??? example "Caddy"

    ```text
    orders.internal {
        tls {
            issuer acme {
                dir https://soaig-control-plane:8443/acme/default/orders/directory
                trusted_roots /etc/soaig/ca.crt
                eab KEY_ID SECRET
            }
        }
        reverse_proxy localhost:8080
    }
    ```

??? example "Certbot"

    ```bash
    export REQUESTS_CA_BUNDLE=/etc/soaig/ca.crt
    certbot certonly --standalone --non-interactive --agree-tos \
      --register-unsafely-without-email \
      --server https://soaig-control-plane:8443/acme/default/orders/directory \
      --eab-kid KEY_ID --eab-hmac-key SECRET \
      --domain orders.internal
    ```

    `certbot renew`, with the same `REQUESTS_CA_BUNDLE`, then renews it. Certbot writes files: set up your server to read them.

We tried these three. Another client works if it knows external account binding (EAB).

### 4. Accept these certificates

Once the server answers in HTTPS, change the service:

```yaml
services:
  - name: orders
    protocol: https
    host: orders.internal
    workspace_authority: true
```

The gateways now check the certificate at each new connection, and refuse the public authorities for this service. The
[health checks](operations.md#health-checks) in HTTPS accept the same certificates, when every service of the upstream names its own
authorities. If these services have different hosts, set the `host` of the health check.

## Live with it

| You want to | Do this |
| --- | --- |
| Know who renews | The tab **Certificates** shows the last use of each access |
| Be warned | A [problem](monitoring.md) opens 14 days before the last certificate of a service expires |
| Stop a server | Stop its renewal, then revoke its certificate. The gateways refuse it within seconds |
| Change the host of a service | Its server must ask for a certificate again: the former one has the former name. The same secret then opens the new name: stop the renewal first if the new host is another server |
| Replace the authority | The gateways accept both until you refuse the former one. The servers that renew change alone within two months |

A certificate lives for 90 days, and the clients usually renew it a month before the end. When the control plane is down, the renewals wait
and the traffic goes on.

## Without ACME

A server without an ACME client can receive a certificate by hand, for a year at most:

```bash
curl -X POST $workspace/server-certificates -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"service": "orders", "days": 365}' | jq -r '.certificate + .private_key' > orders.pem
```

Soaig shows the private key once and does not keep it. To keep it on the server, send a certificate request (CSR) in the field `request`.

!!! note "What it does not do"
    - Update every gateway to 0.13.0 before you use it: an older one refuses the whole configuration as soon as a certificate of a
      service is revoked, and keeps the one that it has.
    - It does not work with `grpcs`, nor on a gateway without a control plane.
    - The certificate is for the `host` of the service. With an [upstream](operations.md#health-checks), every target shows a certificate
      for this same name: the same access works on several servers.
    - A service can begin 50 orders a day.
    - An authority that you refused or deleted never comes back, even in the `authorities` of a service: its list of revoked
      certificates is gone.
    - It signs your servers. For the clients of the gateway, see [mutual TLS](operations.md#mutual-tls).
