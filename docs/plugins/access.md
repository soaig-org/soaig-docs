---
title: "Access plugins: JWT, API keys and groups"
description: "Recognize the clients of your APIs with Soaig: API keys, tokens, sign-in with OpenID Connect, then rights by group."
---

# Access plugins

They answer two questions: who calls, and may they come in? `jwt`, `oidc` and `key-auth` recognize the
[consumer](../docs.md#vocabulary), the client of your API. `acl` checks its groups. `upstream-auth` does the
opposite: it opens a service with an account that your clients never see. `webhook-signature` checks who sends a webhook.

## jwt

<!-- plugin: jwt -->

Use it when your users already have accounts at an identity provider. The gateway checks each token with the public keys of
the issuer, which it reads again every ten minutes. When the issuer does not answer, the known keys stay in use.

```yaml
plugins:
  - name: staff
    plugin: jwt
    service: orders
    config:
      issuer: https://login.example.com
      jwks_uri: https://login.example.com/keys
      audiences: [orders]
```

<!-- settings: jwt -->

- Give `jwks_uri` or `public_key`, not both.
- Set `audiences`, unless you set `resource`. Without them, a token that the issuer made for another application opens this API.
- `scopes` needs `resource`. Together, they let [AI applications sign people in](../connect-ai-apps.md).
- The token comes in `Authorization: Bearer <token>`. It must have an expiration date.

| Answer | Reason |
| --- | --- |
| 401 `unauthorized` | No token, or a token that is expired, badly signed or from another issuer |
| 403 `forbidden` | The token is valid but matches no consumer. `consumer_required: false` accepts it |
| 503 `unavailable` | The gateway could never read the keys of the issuer |

## oidc

<!-- plugin: oidc -->

Use it when you have an OpenID Connect provider, the one that holds the accounts of your company for example. You give its
address, and the gateway reads the rest there. It checks the tokens that applications send, signs people in, or does both.

### Check the tokens of an API

```yaml
plugins:
  - name: company
    plugin: oidc
    service: orders
    config:
      issuer: https://id.example.com/realms/main
      audiences: [orders]
```

Each request needs `Authorization: Bearer <token>`. `audiences` is required here: without it, a token made for any other
application would open this API. The claim `sub` must be the `custom_id` of a consumer, unless you set
`consumer_required: false`.

### Sign people in to a web application

```yaml
plugins:
  - name: company
    plugin: oidc
    service: back-office
    config:
      issuer: https://id.example.com/realms/main
      client_id: back-office
      secret: sso
      redirect_uri: https://app.example.com/oidc/callback
      logout_path: /oidc/logout
      consumer_required: false
      required_claims: { groups: [finance] }
      claim_headers: { X-User-Email: email }
```

1. At the provider, create an application with a password and the code flow. Register `redirect_uri` there.
2. On the gateway, put this password in the file `SOAIG_SECRETS_DIR/<workspace>/sso`.
3. Check that a route with this plugin receives `/oidc/callback` and `/oidc/logout`. The gateway answers them itself.

Someone without a session goes to the provider, then comes back to the page they asked for. Here, only the group `finance`
enters, and the application reads the email address in `X-User-Email`. The gateway removes this header from what a client sends.

The session is in an encrypted cookie, which never reaches your service. The gateways store nothing. After 8 hours by default,
the person goes through the provider again. Someone who leaves the company keeps an open session until then.

### Settings of oidc

<!-- settings: oidc -->

| Answer | Reason |
| --- | --- |
| 302 | A page was asked without a session: the browser goes to the provider |
| 401 `unauthorized` | No valid token, or a script that calls without a session |
| 403 `forbidden` | The claims do not hold the required values, or match no consumer |
| 503 `unavailable` | The provider does not answer, or `issuer` is not exactly the name that it gives itself |

- When the provider is down, the open sessions and the known keys still work.
- The service receives claims of the person, never their access token.
- With `consumer_required: false`, a person has no consumer. `rate-limiting` and `token-budget` then use the IP address:
  everyone behind the address of a company shares the same quota and the same budget.
- Client certificates and signed assertions are not supported.
- Do not put `oidc` and `jwt` on the same route. Keep `jwt` for an issuer that is not an OpenID Connect provider, and to
  [connect AI applications](../connect-ai-apps.md).

## key-auth

<!-- plugin: key-auth -->

The simplest way to recognize an application or a partner. `soaigctl key` generates a key and its hash. Only the hash goes
into the configuration, so nobody can read the key there.

```yaml
plugins:
  - name: clients
    plugin: key-auth
    service: orders
```

<!-- settings: key-auth -->

| Answer | Reason |
| --- | --- |
| 401 `unauthorized` | No key, or a key that is unknown or expired |

### Choose the header of the key

Clients send their key in `X-API-Key`, unless you give other names:

```yaml
plugins:
  - name: clients
    plugin: key-auth
    service: orders
    config:
      header_names: [X-Client-Key, Authorization]
```

- Your list replaces the default one: add `X-API-Key` to it if some clients still use it.
- The gateway reads the first header of the list that is present. If its key is wrong, it does not try the next one.
- With `Authorization`, both `Bearer <key>` and the key alone are accepted.
- The plugin applies to a service, a route or the whole workspace, so each API can have its own header.
- [`fluent-bit`](observability.md#fluent-bit) hides the key, whatever the name of the header.

## webhook-signature

<!-- plugin: webhook-signature -->

Anyone can call the address of a webhook. Only the provider can sign its body, with the secret that it shares with you. The plugin is
not in the image of the gateway: [install it from the marketplace](../marketplace.md), with version 0.10.0 or a newer one.

```yaml
plugins:
  - name: from-github
    plugin: webhook-signature
    route: github
    config:
      provider: github
      secret: github-webhook
```

<!-- settings: webhook-signature -->

Use one route for each provider. On each gateway, write the secret in the file `<workspace>/github-webhook` of the folder
`SOAIG_SECRETS_DIR`. Replace the file to change it: the gateway reads it again within 10 seconds.

| `provider` | Header that is checked | Where to find the secret |
| --- | --- | --- |
| `github` | `X-Hub-Signature-256` | The field **Secret** of the webhook, that you choose |
| `stripe` | `Stripe-Signature` | The signing secret of the endpoint, with its `whsec_` |
| `slack` | `X-Slack-Signature` | The **Signing Secret** of the application |

| Answer | Reason |
| --- | --- |
| 401 `unauthorized` | No signature, a wrong one, or one that is too old |
| 413 `request_too_large` | The body is over the limit of the service |
| 503 `webhook_secret_unavailable` | The gateway does not have the secret |

- **The clock of the gateway must be right** for Stripe and Slack: they sign the time, and a webhook is refused after `max_age` seconds.
- **GitHub does not sign the time**: a person who records a webhook can send it again.
- **None of them signs the path or the other headers**, such as `X-GitHub-Event`. Give each webhook its own secret.
- A webhook has no consumer: [`rate-limiting`](traffic.md#rate-limiting) counts it by address.

## acl

<!-- plugin: acl -->

Add it to `jwt` or `key-auth`, on a route that only some clients may use. The groups are in the settings of each consumer.

```yaml
plugins:
  - name: partners-only
    plugin: acl
    route: orders
    config:
      allow: [partners]
```

<!-- settings: acl -->

At least one of the two is required.

| Answer | Reason |
| --- | --- |
| 403 `forbidden` | The consumer is not in the right group, or no plugin recognized a consumer |

## upstream-auth

<!-- plugin: upstream-auth -->

Your clients keep their Soaig key to use a SaaS, and never see its account.

```yaml
plugins:
  - name: crm-account
    plugin: upstream-auth
    service: crm
    config:
      secret: crm
      oauth2:
        token_url: https://login.crm.example.com/oauth/token
        client_id: soaig
        scopes: [contacts.read]
```

<!-- settings: upstream-auth -->

The gateway renews the OAuth token before it expires. Add [`key-auth`](#key-auth) or [`jwt`](#jwt) on the same service:
without it, anybody who reaches the route uses your account. Bind the plugin to a consumer to give this one another account.

Cookies do not pass, in either direction: a session opened with your account would work without the gateway. An account for
each person, with their consent, is not supported.
