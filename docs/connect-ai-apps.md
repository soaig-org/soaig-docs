---
title: "Connect ChatGPT, Claude and Gemini"
description: "Open your API in ChatGPT, Claude, Gemini, VS Code or Microsoft 365 Copilot with Soaig: what each one accepts, and the steps."
---

# Connect ChatGPT, Claude and Gemini

An API that Soaig [exposes over MCP](ai-gateway.md#exposing-an-api-in-one-click) has one address, such as
`https://mcp.example.com/catalog/mcp`. You give this address to each chat application. The application then calls your
tools, and shows the [interface](ai-gateway.md#mcp-apps) of those that have one.

## What each application accepts

| Application | Interface | No key | Sign-in | Soaig key | For whom |
| --- | --- | --- | --- | --- | --- |
| [ChatGPT](#chatgpt) | Yes, on the web | Yes | Yes | No | Business, Enterprise and Edu. Pro, for tools that read |
| [Claude](#claude) | Yes | Yes | Yes | In beta | Every plan |
| [Gemini Enterprise](#gemini-enterprise) | Yes, on the web | Yes | Yes | No | Enterprise plans, if Google allows your project |
| [Gemini app](#gemini-app) | Not documented | Not documented | Yes | No | Personal accounts of adults in the United States |
| [VS Code](#vs-code) | Yes, experimental | Yes | Yes | Yes | Users of Copilot |
| [Microsoft 365 Copilot](#microsoft-365-copilot) | Yes | To try | Yes | No | Developers of agents |

Sign-in means OAuth: each person signs in with the account of your company, and the application never sees a password.

!!! note "Where this comes from"
    The documentation of each application, read on 22 December 2026. These products change often. We tried a
    public route and its interface in ChatGPT, on the same day. Claude stopped after its first request, see
    [below](#claude). The other applications, and the sign-in with OAuth inside an application, were not tried.

## Prepare the gateway

### 1. Choose who may enter

#### Private data: people sign in

Your identity provider signs people in and issues the tokens. The plugin [`jwt`](plugins/access.md#jwt) checks them, and
`resource` tells the applications where to sign in:

```yaml
format: soaig/v1

services:
  - name: orders
    host: orders.internal
    port: 8080

routes:
  - name: orders
    service: orders
    hosts: [mcp.example.com]
    paths: [/orders]

plugins:
  - name: people
    plugin: jwt
    service: orders
    config:
      issuer: https://login.example.com/realms/shop
      jwks_uri: https://login.example.com/realms/shop/protocol/openid-connect/certs
      resource: https://mcp.example.com/orders/mcp
      scopes: [orders]
      consumer_required: false
  - name: orders-mcp
    plugin: mcp
    service: orders
    config:
      tools:
        - name: listOrders
          description: Lists the orders, the most recent first.
          path: /orders
          view: data
```

- `resource` is the exact address that you give to the applications.
- `consumer_required: false` lets in everyone that the provider accepts for this API. Without it, each person must be a
  consumer of Soaig, whose `custom_id` is the `sub` claim of the token.
- `scopes` are asked of the provider. Soaig does not check them.

The provider needs four things:

| It must | Why |
| --- | --- |
| Sign in with the authorization code flow and PKCE (`S256`) | The applications use nothing else |
| Register the applications by themselves, or let you create a client for each | Each application identifies itself to the provider |
| Issue access tokens in JWT format | Soaig checks them without calling the provider |
| Write the address of `resource` in the `aud` claim | A token of another API is refused. If the provider writes another value, put it in `audiences` |

We tried the whole sign-in with Keycloak 26.8 and the official MCP library. In Keycloak, the `orders` scope is a client
scope with an **Audience** mapper that adds the address of `resource`.

#### Public data: no key

An address without a key is open to the whole Internet, and so is **its whole route**, not only its tools: the requests
that write too. Give these applications their own route, to an API or a part of an API that is public and only reads:

```yaml
format: soaig/v1

services:
  - name: catalog
    host: catalog.internal
    port: 8080
    path: /public # the only part of the API that this route opens

routes:
  - name: catalog
    service: catalog
    hosts: [mcp.example.com]
    paths: [/catalog]

plugins:
  - name: catalog-limit
    plugin: rate-limiting
    route: catalog
    config:
      by: route
      limits:
        - { window: minute, limit: 300 }
  - name: catalog-mcp
    plugin: mcp
    route: catalog
    config:
      tools:
        - name: listProducts
          description: Lists the products on sale, with their price and their stock.
          path: /products
          view: data
```

`path` keeps the rest of the API out of reach. The limit is counted for the route, because the users of a chat
application may all arrive from the same addresses.

### 2. Make it reachable in HTTPS

The applications call the gateway from their own servers. They need a public name, a certificate from a known authority
with its full chain, and port 443. Give the [certificate](operations.md#https) to Soaig, which listens on port 8443, or
to your load balancer.

### 3. Check the address

From a computer outside your network:

```bash
curl https://mcp.example.com/catalog/mcp -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

The answer lists `listProducts`. The part `"resourceUri":"ui:\/\/soaig\/data"` says that the tool has an interface.

For a private route, the answer is an error 401. Its header `WWW-Authenticate` gives the address of a document, that
names your provider:

```bash
curl https://mcp.example.com/orders/mcp/.well-known/oauth-protected-resource
```

## Connect each application

### ChatGPT

On the web:

1. Open [Plugins](https://chatgpt.com/plugins), choose **+**, then **Add custom MCP server**.
2. Give a name, and the address in **Server URL**.
3. For the authentication, choose **OAuth**, or **No authentication** for public data.
4. Accept the warning, choose **Create as a plugin**, then install it and sign in.
5. In a new chat, type `@`, choose the plugin, and ask: "Show me the products on sale".

In a company, an administrator then publishes it for the others. OpenAI documents
[the steps](https://developers.openai.com/api/docs/guides/developer-mode) and
[the plans](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt).

### Claude

1. Open [**Customize > Connectors**](https://claude.ai/customize/connectors) and choose **Add custom connector**. With a
   Team or Enterprise plan, an owner does it in **Organization settings > Connectors**, with **Add > Custom**.
2. Give the address in **MCP server URL**.
3. If Claude asks for the authentication, choose **Sign in now**, or **No sign-in** for public data.
4. Choose **Add**, then sign in. In a chat, **+ > Connectors** turns it on.

If your provider does not let applications register by themselves, create a client with the redirect address
`https://claude.ai/api/mcp/auth_callback`, and give its identifier to Claude in the same form.

If the form has a part **Request headers**, your organization can send a key: choose `x-api-key` and paste a Soaig key.
Everyone who uses the connector shares it. See the
[documentation of Claude](https://claude.com/docs/connectors/custom/add-unlisted).

!!! warning "Claude may not reach a server without sign-in"
    In our test, Claude received a correct answer to its first request, then stopped with the message "Couldn't reach the
    MCP server". [Other MCP servers](https://github.com/anthropics/claude-ai-mcp/issues/1214) report the same since
    November 2026.

### Gemini Enterprise

An administrator does it, in the Google Cloud console:

1. In **Gemini Enterprise > Apps**, open your application, then **Connected Data Stores > New data store**.
2. Search for **Custom MCP Server** and choose **Add MCP server**.
3. Choose **OAuth 2.0** and give the address, then the authorization and token addresses of your provider and the client
   that you created there. For public data, choose **No authentication**.
4. In **Actions**, choose **Reload custom actions**, select the tools, then **Enable actions**.
5. In **Configurations > Feature Management**, turn on **Enable MCP Apps**.

Google documents [the connection](https://docs.cloud.google.com/gemini/enterprise/docs/connectors/custom-mcp-server/set-up-custom-mcp-server)
and [the interfaces](https://docs.cloud.google.com/gemini-enterprise/client/enterprise/admin/configure-mcp-apps).

### Gemini app

On a computer, at [gemini.google.com](https://gemini.google.com): **Settings > Connected Apps > Add a custom app**, then
the address. If your provider does not let applications register by themselves, give your client in **Advanced
features**. Google does not say whether the interface is shown. See
[its help](https://support.google.com/gemini/answer/17209137).

### VS Code

VS Code signs people in, and can also send a key. For a key, write `.mcp.json` at the root of your project, and put the
key in the variable `SOAIG_KEY` of your environment, never in the file:

```json
{
  "mcpServers": {
    "orders": {
      "type": "http",
      "url": "https://gateway.example.com/orders/mcp",
      "headers": { "X-API-Key": "${SOAIG_KEY}" }
    }
  }
}
```

See the [reference of VS Code](https://code.visualstudio.com/docs/agents/reference/mcp-configuration).

### Microsoft 365 Copilot

Copilot reaches an MCP server through an agent, that a developer builds with Microsoft 365 Agents Toolkit. Without
sign-in, it is only for development. See the
[documentation of Microsoft](https://learn.microsoft.com/en-gb/plugins/plugin-mcp-apps).

## Who writes the interface

Nobody, today: Soaig provides it. One page shows the answer of any tool that has `view: data`, as a table or as fields.
In MCP Apps in general, the developer of the server writes a web page for each need. Attaching
[your own](ai-gateway.md#your-own-interfaces) to a tool is planned.

## When something is missing

| What you see | What to check |
| --- | --- |
| The application cannot connect | The address ends with `/mcp`, and the command above answers from outside your network |
| Error 401 | The route asks for a key or a token that the application does not send |
| Signing in works, then the application is refused | The `iss` and `aud` claims of the token are those of the configuration |
| Error 403 | The person is not a consumer: create it, or set `consumer_required: false` |
| Text instead of a table | The tool has `view: data`, and the application shows the interfaces |
| A new tool or interface does not appear | Many applications keep the list of the tools: refresh it in their settings |
