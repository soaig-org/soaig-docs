---
title: "Admin API: configure the gateway over REST"
description: "The Soaig Admin API: authentication, resources, examples with curl and state of the gateways."
---

# Admin API

The control plane serves a REST API, which [`soaigctl`](configuration.md#the-command-line) uses too. Its full contract is
[`api/openapi.yaml`](https://github.com/soaig-org/soaig-core/blob/main/api/openapi.yaml), also served by a
running control plane at `/openapi.yaml`.

!!! warning "Keep it private"
    The Admin API speaks plain HTTP. Keep it on a private network or behind a TLS proxy.
    `SOAIG_ADMIN_ALLOWED_IPS` also limits who can reach it, such as `10.0.0.0/8,192.0.2.7`.

## The portal

The control plane also serves a web interface, at `/portal/`: <http://localhost:8001/portal/> in development. It shows the
traffic of the gateways and edits their configuration, through the same API. Sign in with the administrator token, then
create an account for each person. `SOAIG_PORTAL=off` disables it. Its [manual](portal.md) shows every screen.

## First call

With the [quick start](getting-started.md), the token is in `.env`:

```bash
export SOAIG_ADMIN_TOKEN=$(sed -n 's/^SOAIG_ADMIN_TOKEN=//p' .env)
curl -X POST http://localhost:8001/v1/workspaces/default/services \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"name": "httpbin", "protocol": "https", "host": "httpbin.org"}'
```

## Resources

They live under `/v1/workspaces/{workspace}/`, with the [same fields](configuration.md) as in a file. Each one can be listed, created, read, replaced and deleted.

| Resource | What it is |
| --- | --- |
| `services` | An API behind the gateway |
| `routes` | The requests that go to a service |
| `upstreams` | A set of addresses that share the traffic of a service |
| `consumers` | An application or a person that calls the APIs |
| `keys` | An API key of a consumer |
| `plugins` | A [plugin](plugins.md), bound to a workspace, a service, a route or a consumer |

`PUT /v1/workspaces/{workspace}/config` applies a whole file at once. With `?dry_run=true`, it only lists
the changes.

`/v1/workspaces/{workspace}/alerts` says who [receives the problems by email](monitoring.md#receive-an-email), and
`/v1/workspaces/{workspace}/status-page` opens a [public status page](monitoring.md#publish-a-status-page).

## Users and roles

Each person gets an account, with a role in each workspace. The role of the workspace `*` applies to all of them, the
next ones included, and the role of a workspace replaces it there.

| Who | What they can do |
| --- | --- |
| Administrator | Everything: users, workspaces and every configuration |
| `editor` | Change the configuration of a workspace |
| `viewer` | Read it |
| `none` | Nothing. It closes a workspace that the role of `*` opens |

The administrator token creates the first account. The audit log then tells who changed what, with the content before
and after:

```bash
curl -X POST http://localhost:8001/v1/users \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"name": "ada", "first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com",
       "password": "change me at once", "roles": {"default": "editor"}}'
curl "http://localhost:8001/v1/audit?workspace=default" -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN"
```

The names and the email address are optional. A person signs in with their username or with their address, which
belongs to one account only. The audit log tells that these details changed, without showing them.

A password has 12 characters or more, and 15 for an administrator. Soaig refuses those that are easy to guess, such as a common word
followed by a year, or the name of the person. A password that exists keeps working until it changes.

A script uses a token with a name and an end date, which has the rights of its user.

### Two-factor authentication

A new installation asks everyone who has a password for a second factor: the code of an authenticator application. One that was created
before 0.13.0 does not, until an administrator requires it. You choose what is accepted, for everyone at once, in
**Users** in the portal or with the API:

```bash
curl -X PUT http://localhost:8001/v1/second-factor \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"methods": ["app", "email"]}'
```

| Method | What the person gives | What the control plane needs |
| --- | --- | --- |
| `app` | The code of an application such as Google Authenticator or Microsoft Authenticator | The file `encryption.key` in `SOAIG_TLS_DIR`, which `soaigctl certs` creates |
| `email` | A code that they receive by email | [`SOAIG_SMTP_SERVER`](settings.md#monitoring-and-email), and an address for each user |

With `app` alone, each person adds the application the next time that they sign in. With both, they receive a code by email,
unless they add an application on the page of their account. An empty list goes back to the password alone.

- **Requiring another method closes the sessions of the other users.** Tell them first.
- **A lost phone**: one of the ten recovery codes replaces it. Without them, an administrator removes the application on the
  page of the user, or with `DELETE /v1/users/{name}/authenticator`.
- **Wrong codes**: after five, the account waits before the next one, up to an hour.

!!! warning "What it does not cover"
    The tokens, `SOAIG_ADMIN_TOKEN` included, open the Admin API without a second factor. The accounts of an identity
    provider do not change either: require the second factor there.

### Single sign-on

People can also open the portal with the account of their company, through its OpenID Connect provider:

1. At the provider, create a client with the callback address `<SOAIG_PUBLIC_URL>/v1/session/oidc/callback`.

2. Give these variables to the control plane, then restart it:

    | Variable | Meaning |
    | --- | --- |
    | `SOAIG_OIDC_ISSUER` | Address of the provider |
    | `SOAIG_OIDC_CLIENT_ID`, `SOAIG_OIDC_CLIENT_SECRET` | What the provider gave you for Soaig |
    | `SOAIG_PUBLIC_URL` | Address of the control plane in the browsers, in HTTPS |
    | `SOAIG_OIDC_NAME` | Name on the button of the portal, `SSO` by default |
    | `SOAIG_OIDC_GROUPS_CLAIM` | Field of the identity token that lists the groups, `groups` by default |

3. Give rights to the groups of the provider. A person who has none cannot sign in:

```bash
curl -X PUT http://localhost:8001/v1/groups/platform-team \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"administrator": false, "roles": {"default": "editor"}}'
```

!!! warning "A viewer reads the secrets too"
    A secret written in the settings of a plugin is stored and returned as it is, see
    [the known limits](security.md#known-limits).

## Let people create their own account

An administrator can open the sign-up to the email addresses of some domains. Each person then creates an account, and a
workspace that they edit. It is closed by default.

1. Give `SOAIG_PUBLIC_URL` to the control plane, and a way to know who people are: `SOAIG_SMTP_SERVER` and
   `SOAIG_SMTP_FROM` to send them a link by email, or your [identity provider](#single-sign-on). You can have both. See
   [the settings](settings.md#control-plane).

2. Point `*.apis.example.com` to the gateways, with your own domain.

3. Open the sign-up, in **Users** in the portal or with the API:

```bash
curl -X PUT http://localhost:8001/v1/sign-up \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"enabled": true, "email_domains": ["example.com"], "host_domain": "apis.example.com",
       "plugins": ["key-auth", "rate-limiting"], "cluster": null}'
```

On the sign in page, the person chooses **Create an account**:

- With an email, they receive a link. It works once, for an hour. They choose one name, for their account and for their
  workspace, and a password.
- With the identity provider, they sign in there, then only choose the name of their workspace. This is for people whose
  groups give no right in Soaig. The others are signed in with their rights.

The workspace `shop` only serves `shop.apis.example.com`. The person sees no other one, unless a group gives them more.

`plugins` lists what the new workspaces may use, and `null` allows everything. `cluster` names the cluster that serves
them. With `null`, only the gateways without cluster do. A change applies to the next workspaces only.

!!! warning "Only open it to people you trust"
    Whoever edits a workspace can make the gateways call any address that they reach, those of your private network
    included.

The email domains also apply to the people of the identity provider. An address that the provider marks as not verified is
refused.

Someone who leaves keeps an account with a password until an administrator deletes it. An account of the identity provider
stops opening Soaig once the provider refuses the person.

## Reserve hosts for a workspace

Workspaces share the hosts and the paths of the gateways. Without a limit, the route of an `editor` can take the traffic of
another workspace. From version 0.4.0, an administrator gives a workspace the hosts that it serves:

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"hosts": ["shop.example.com", "*.shop.example.com"]}'
```

- A route without host serves all of these hosts, and follows the list when it changes. Until version 0.4.0, it was
  refused.
- A route can still name its hosts, among these ones. `*.shop.example.com` covers every host under it.
- The other workspaces cannot use these hosts, unless an administrator gives them the same ones.
- A list that an existing route breaks is refused, with the name of the route.
- `null` removes the limit: a route without host then answers on every host. An empty list allows no route.

!!! warning "Before you go back to version 0.4.0"
    It refuses every change while a workspace with a list has a route without host. Name the hosts in these routes first.

!!! warning "Give a list to every workspace"
    A workspace without list can have a route without host. It then receives the requests to your reserved hosts that no
    other route matches. When every workspace has its list, this cannot happen.

## Give a certificate to a workspace

The gateways serve the [hosts of a workspace](#reserve-hosts-for-a-workspace) in HTTPS with its own certificates. Without
a list of hosts, they are the ones that its routes name. The gateways need [HTTPS](operations.md#https), and only an administrator changes the certificates.

### Your certificate

Give the certificate in PEM, followed by the ones of its authority, and its private key:

```bash
jq -n --rawfile certificate shop.crt --rawfile private_key shop.key '$ARGS.named' \
  | curl -X PUT http://localhost:8001/v1/workspaces/default/certificates/main \
      -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d @-
```

- The certificate must name a host of the workspace. It is only used for these hosts, 10 seconds later at most.
- Another `PUT` on the same name replaces it, without a restart.
- `GET /v1/workspaces/default/certificates` tells when each certificate expires. No answer gives a private key.

!!! warning "Protect the private keys"
    The database holds them encrypted with `encryption.key`, a file of the folder `SOAIG_TLS_DIR` of the control plane. An older
    installation creates it when you run [`soaigctl certs`](deployment.md#with-files-instead-of-tokens) again with the same options.
    Keep a copy of it: without this file, you add your certificates again.

    The Admin API refuses a private key that comes in clear from another machine. Put it behind a proxy with HTTPS that sends
    `X-Forwarded-Proto`, and name this proxy in `SOAIG_ADMIN_TRUSTED_PROXIES`.

### Let's Encrypt

The control plane can also obtain the certificates from [Let's Encrypt](https://letsencrypt.org), and renew them in time:

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"automatic_certificates": true}'
```

Each host gets its own certificate, unless you gave a valid one. The `GET` above tells what was obtained, what failed and why, and
when the control plane tries again.

- The workspace needs [a list of hosts](#reserve-hosts-for-a-workspace): the ones that its routes name are not enough here.
- The DNS must lead each host to the gateways, and port 80 of the Internet to their port 8000: Let's Encrypt checks it there.
- The control plane needs an access to the Internet and `encryption.key`. The gateways do not.
- A host such as `*.shop.example.com` is left out: give it your own certificate.
- When a load balancer ends HTTPS in front of the gateways, the certificate goes on the load balancer.
- This switch accepts the [terms of Let's Encrypt](https://letsencrypt.org/repository/), which publishes the name of each host
  that it signs.

## Choose the plugins of a workspace

Every workspace may use all the plugins. From version 0.5.0, an administrator can choose them:

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"plugins": ["key-auth", "rate-limiting"]}'
```

- The list turns nothing on. It says what the workspace may use, and holds for everyone, administrators included.
- A list that leaves out a plugin in use is refused, with the names of what uses it. A plugin that is off counts too.
- `null` allows every plugin again, the future ones included. An empty list allows none.
- This request does not change the hosts, and the one for the hosts does not change the plugins.

To choose what a gateway loads, whatever the workspace, use [`SOAIG_PLUGINS`](architecture.md#small-on-purpose).

## Say which workspaces serve production

Since version 0.12.0, an administrator can give a type to a workspace, `production` or `non-production`:

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"type": "production"}'
```

The portal shows it to everyone who may read the workspace. It is a label: the gateways do not receive it. A workspace has none, `null`,
until someone chooses.

## Say who manages a workspace

An administrator names one user, whom the members of the workspace may contact:

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"manager": "ada"}'
```

Everyone who may read the workspace gets their name and their email address in `manager_profile`. This gives them no right. `null` removes
the manager, and so does deleting the user.

## Checked before it is saved

A change is checked as a whole. A configuration that a gateway could not run is refused, with the list of
its problems. An accepted one publishes a new version, which the gateways apply within seconds.

## State of the platform

| Address | What it tells |
| --- | --- |
| `GET /v1/data-planes` | The gateways, their state, and which ones are to upgrade. Also the last release of Soaig, when it is newer |
| `GET /v1/clusters` | The [clusters of gateways](deployment.md#separate-the-projects) and their workspaces |
| `GET /v1/activity` | Which services answer, and which consumers use them |
| `GET /v1/token-budgets` | What each consumer used of its [budget of LLM tokens](ai-gateway.md#follow-the-budget-of-each-consumer) |
| `GET /v1/costs` | What the [calls and the tokens that have a price](plugins/traffic.md#pricing) cost each month, in JSON or in CSV |
| `GET /v1/findings` | What the [firewall](waf.md) found in the last day |
| `GET /v1/bans` | The addresses that the plugin [`ban`](plugins/security.md#ban) refuses |
| `GET /v1/problems` | The [problems](monitoring.md) that the monitoring found |
| `GET /v1/cost-budgets` | What is spent this month of the [budgets of your APIs](plugins/traffic.md#cost-budget) |
| `GET /v1/traffic/countries` | How many requests came from each country in the last hour, with the plugin [geoip](plugins/security.md#geoip) |
| `GET /v1/settings` | The [settings in use](portal.md#see-the-settings-in-use), for the administrators. A secret is never shown |
| `GET /v1/snapshot` | The version of the active configuration |
| `GET /v1/plugins` | The available plugins and the schema of their configuration |
| `GET /v1/marketplace`, `GET /v1/installed-plugins` | The plugins of the [marketplace](marketplace.md), and the ones that are installed |
| `POST /v1/installed-plugins` | Sends [your own plugin](marketplace.md#try-your-own-plugin). `PUT /v1/installed-plugins/{name}/workspaces` chooses who may use it |
| `GET /metrics` | The [metrics of the control plane](integrations.md#know-which-gateways-are-late), for Prometheus |
| `GET /healthz`, `GET /readyz` | Whether the process runs, whether the database answers |
