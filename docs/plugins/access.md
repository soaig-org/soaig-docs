---
title: "Access plugins: JWT, API keys and groups"
description: "Recognize the clients of your APIs with Soaig: API keys, signed tokens of an identity provider, then rights by group."
---

# Access plugins

They answer two questions: who calls, and may they come in? `jwt` and `key-auth` recognize the
[consumer](../docs.md#vocabulary), the client of your API. `acl` checks its groups. `upstream-auth` does the
opposite: it opens a service with an account that your clients never see.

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
- `scopes` needs `resource`. Together, they let [AI applications sign people in](../connect-ai-apps.md).
- The token comes in `Authorization: Bearer <token>`. It must have an expiration date.

| Answer | Reason |
| --- | --- |
| 401 `unauthorized` | No token, or a token that is expired, badly signed or from another issuer |
| 403 `forbidden` | The token is valid but matches no consumer. `consumer_required: false` accepts it |
| 503 `unavailable` | The gateway could never read the keys of the issuer |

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
- If you use [`fluent-bit`](observability.md#fluent-bit), add your header to its `hide` setting.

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
