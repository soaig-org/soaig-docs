---
title: "Admin portal: user manual with screenshots"
description: "How to use the Soaig portal: follow the traffic, publish and protect an API, manage API keys, users and the audit log."
---

# Admin portal

The portal is the web interface of Soaig. You follow the traffic of your gateways there, and you change their
configuration without writing a file.

<!-- screenshot: fleet | The fleet page: requests per second, errors, and the state of each workspace -->

The screenshots show version 0.12.0, with the APIs of an imaginary shop. Click one to see it in full size.

## Sign in

The control plane serves the portal at `/portal/`. On your computer, it is at <http://localhost:8001/portal/>. To start
Soaig, see [Quick start](getting-started.md).

<!-- screenshot: sign-in | The page where the first administrator chooses a name and a password -->

The first time, nobody has an account yet:

1. Run `soaig-control-plane admin-link` in the container of the control plane. The page gives the command for
   Docker Compose, and Helm prints the one for Kubernetes.
2. Open the link that it writes, and choose your name and your password.

You are the first administrator. The link works once, for an hour. The same command gives a new password to someone who lost theirs:
choose the name of the account that exists. It becomes an administrator.

When the control plane knows [the provider of your company](admin-api.md#single-sign-on), the page also has a button to
sign in with it.

The page then asks for a code, unless an administrator chose [another rule](admin-api.md#two-factor-authentication). The
first time, scan the QR code with your authenticator application, type the six digits, and save the ten recovery codes: they
are shown only once.

When the control plane has a token in `SOAIG_ADMIN_TOKEN`, the page also accepts it. Keep it for scripts: it belongs to nobody, so the
audit log cannot tell who used it. A session ends after 12 hours, after 30 minutes without activity, or when you close
the tab. `SOAIG_SESSION_HOURS` and `SOAIG_SESSION_IDLE_MINUTES` change these times.

From another machine, open the portal in HTTPS: in HTTP, it refuses the sign-in, because anybody on the way could read your password. Put a
proxy with a certificate in front of it, or use a tunnel, as the [quick start](getting-started.md#on-a-server) shows.
An installation created before 0.13.0 only warns, until you set `SOAIG_ADMIN_HTTPS_ONLY` to `on`.

## Find your way

The menu on the left has three parts:

- **Fleet**, **Infrastructure**, **Clusters**, **Security** and **Token budgets**: the gateways, their traffic, what they serve, the
  attacks that they find, and the LLM tokens that they count.
- **Workspace**: the APIs and their rules. The list at the top changes the workspace.
- **Users**, **Email alerts**, **Marketplace**, **System settings** and **Audit log**: who can do what, who is told of a problem, the plugins to
  install, the settings in use, and who changed what. Only an administrator sees the first four.

At the bottom, you read the version of the control plane. After a change, the page **Fleet** tells which gateways run it: all of them
are synchronized in a few seconds.

**Reduce the menu** only keeps its icons, and **Full screen** hides the rest of the browser, for a screen on a wall.

In the bar at the top, you choose the language and the light or dark theme, and you open your account.

<!-- screenshot: palette | The search window, with the objects whose name contains "orders" -->

`Ctrl K`, or `⌘K` on a Mac, opens the search. Type a few letters of a page, an object or an action such as "new route",
then press `Enter`. The portal also works on a phone.

## Follow the traffic

**Fleet** shows the requests per second, the share of 5xx errors and the open connections of all gateways together. The
page updates by itself. Move the pointer over the chart to read a moment.

The chart starts when you open the portal: it keeps no history. To keep one, connect
[Prometheus and Grafana](integrations.md).

Below, a summary of the workspaces shows first the ones that need care. Then comes the list of the gateways:

| State | Meaning |
| --- | --- |
| Synchronized | The gateway runs the latest configuration |
| Synchronizing | It has not applied the latest one yet |
| Configuration refused | It keeps the previous one. Its page says why |
| Offline | It missed three [reports](settings.md), and has been silent for 30 seconds at least. It may still serve your clients |

The table also gives the version of Soaig of each gateway. **To upgrade** marks the ones that are older than the control
plane: they refuse a configuration that uses newer features. **Clusters** counts them for each cluster. To get an alert,
see [Know which gateways are late](integrations.md#know-which-gateways-are-late).

When a route has the plugin [geoip](plugins/security.md#geoip), a map shows how many requests came from each country in the last hour.
Move the pointer over a disc, or over a row of the table, to read it. The routes without this plugin are not counted.

<!-- screenshot: countries | The map of the requests by country, in the last hour -->

When a newer Soaig is published, a banner at the top of every page gives the link to its release notes. Once you close it, this
browser does not show it again for that version. [Update](operations.md#update) tells how to turn this off for everyone.

Choose a gateway to see its details.

<!-- screenshot: gateway | The page of a gateway: its traffic, its version, its memory and the health of its targets -->

**Health of the targets** shows which addresses of your APIs answer. Here, `catalog-2` is down: the gateway sends its
traffic to `catalog-1`.

**Add a gateway** writes the command that starts a new one, with a token that works once. Copy it before you close the window: the token
is not shown again. See [Start a gateway](deployment.md#2-start-a-gateway).

<!-- screenshot: new-gateway | The window that adds a gateway, with its command and its token -->

## See the whole platform

**Infrastructure** draws the platform on one page: the control plane, the gateways, the services of each workspace and the
consumers that use them.

<!-- screenshot: infrastructure | The infrastructure map: three gateways, the services of the shop and the active consumers -->

A service shows the last 5xx answer of the past two minutes, or the targets that are down. A consumer appears for five
minutes after a request with its key or its token. The list at the top keeps a single workspace.

**Clusters** groups the gateways by project. You choose there which workspaces each cluster serves, see
[Separate the projects](deployment.md#separate-the-projects).

## Publish an API

Two objects are enough: a **service** says where your API is, a **route** says which requests go to it.

**Publish an API**, on the page **Services**, creates both from a few questions, and a key for the first client if you want.

<!-- screenshot: publish | The page that publishes an API in a few questions -->

To choose every setting, create them one by one.

### 1. Create the service

Open **Services**, then **New service**. Give it a name, and the host and port of your API. The other fields have a
default value.

<!-- screenshot: service | The form of a new service -->

The button **Code**, at the top of the page, shows the same thing in YAML and in `curl`. Copy it to do it again from Git or from a
script. The other forms have the same button.

<!-- screenshot: code | The window of the button Code: a route in YAML, to copy -->

### 2. Create the route

On the page of the service, choose **New route**: the service is already filled in. Give a host, a path, or both.

<!-- screenshot: route | The route "orders": its host, its path and its methods -->

**Strip path** removes the path of the route before calling your API: `/orders/42` arrives as `/42`. Clear the box if your
API expects the whole path.

Choose **Create**. The gateways serve your API a few seconds later.

### Share the traffic between several addresses

Create an **upstream** with the addresses of your API, then choose it in the service. Turn on its health check: an address
that stops answering gets no more traffic until it is back.

### Stop a service or a route

The list of the services tells the health of each one. This list and the one of the routes have a switch. Turn it off, and the requests get a 503 a few seconds later. A
service that is off stops all its routes. Nothing is lost: turn it on, and the traffic comes back.

### Leave a note

The form of a service, of a route or of a consumer ends with **Notes**: write there why it exists, who to ask, or what to check before a
change. Everyone who reads the workspace sees it. A change of the notes alone sends nothing to the gateways.

## Protect an API

Each rule is a [plugin](plugins.md). On the page of a route, open the tab **Plugins**, choose **Add a plugin**, then pick one.

<!-- screenshot: plugins | The catalog of plugins, by category -->

A service, a consumer and a workspace have the same tab. A plugin of the workspace applies to all its traffic.

The tab lists everything that applies there, from the first to the last to run, with what comes from the service or from the
workspace. To change the order, drag a plugin or use its arrows: see [Order of the plugins](plugins/order.md).

<!-- screenshot: order | The plugins of the route "orders", from the first to the last to run -->

### Ask for an API key

1. In the tab **Plugins** of the route, add `key-auth`. Calls without a key now get a `401` answer.
2. In **Consumers**, create the application that calls your API.
3. On its page, choose **New API key**. You can set an end date.

<!-- screenshot: key | The window that shows a new API key, once -->

!!! warning "The key is shown once"
    Copy it at once. Soaig only keeps its hash: if you lose it, delete it and create another one.

The application sends its key in the `X-API-Key` header. To use
[another header](plugins/access.md#choose-the-header-of-the-key), change `header_names` in the settings of the plugin.

### Set a quota

Add the `rate-limiting` plugin to the route, with one or more limits.

<!-- screenshot: quota | The settings of a quota: 250 requests per second and one million per day -->

By default, each consumer has its own quota. To stop a plugin for a while, use its switch in the
list of plugins. The portal asks first when this plugin protects an API.

!!! warning "Deleting a plugin can open an API"
    Without its `key-auth` plugin, a route answers everyone.

### Read what the WAF finds

The page **Security** shows what the plugin [`waf`](plugins/security.md#waf) found in the last 24 hours: the suspicious requests by hour,
and the routes that they target. Choose a route to see the rules that match the most and its last requests. **Details** tells
why a request looks like an attack: its rules, and the fields where they match. The values of the fields never leave the
gateway.

<!-- screenshot: attacks | The attacks on the catalog: the rules that match the most, and the last suspicious requests -->

When a route has the plugin [geoip](plugins/security.md#geoip), a map shows the countries that these requests come from, with the
banned addresses. Choose a country to see only its requests.

When you know that a request is harmless, choose **Ignore…** next to its rule. The portal proposes the field, and adds the
exception to the plugin. When only attacks are left, change the `mode` of the plugin to `block`.

The gateways keep these findings in memory, and a gateway that restarts forgets its own. For a longer history, or to receive an
alert, use the metric `soaig_waf_requests_total` in Prometheus, or send the logs with `http-log` or `fluent-bit`.

### Hold during an attack

When an attack comes from many addresses at once, open the page **Security** and choose **Under attack…**. The clients with a valid key
pass as usual, and the others are slowed down, or all refused if you prefer.

<!-- screenshot: under-attack | The window that turns the mode on: when it stops, and what happens to the clients without a key -->

The mode stops by itself after an hour, unless you choose another duration. Until then, a notice on the same page counts the refused
requests, and lets you stop the mode or keep it one hour more. See the plugin [`under-attack`](plugins/security.md#under-attack).

### Follow the token budgets

When the plugin [`token-budget`](plugins/ai.md#token-budget) limits the calls to your models, the page **Token budgets** shows what
each consumer used today or this month, what is left, and when the count goes back to zero. The ones that are the closest to their limit
come first.

<!-- screenshot: quotas | The token budgets of the consumers: one is used up, another one nearly -->

**Nearly** appears from 80% of the budget, and **Used up** when the gateway refuses the next calls. To give more tokens to a
consumer, choose the budget in the last column. **Set a budget** creates one, for everyone or for one consumer.

A consumer appears after its first call of the day or of the month. The past days and months are not kept.

### Read the costs

When the plugin [`pricing`](plugins/traffic.md#pricing) gives a price to your calls, the page **Costs** shows what the month costs so far, what it
will cost at this pace, and what the month before cost. The menu shows this page once a first call has a price.

The [budgets](plugins/traffic.md#cost-budget) of the current month come first, the closest to their end at the top. Each one shows what is
spent, and whether the calls are refused. Choose its name to change it.

<!-- screenshot: costs | The costs of the month: the budget of an API, then each consumer -->

Group the costs by consumer, service, route or workspace, and choose a name to see each of its routes and prices. **Export as CSV** gives
the month as a file for a spreadsheet. The past months stay available.

When your models have [prices](plugins/traffic.md#token-prices), the table **Models** shows the tokens that each one read and wrote, and what they
cost. A budget given to each user has a line for each of them, the closest to its end first.

### Change the JSON of an API

The form of the plugin [`data-mapper`](plugins/transformation.md#data-mapper) tries your filter while you write it. Paste an example of
the JSON that arrives: the result appears next to it, or the place of the mistake. The example is not saved.

<!-- screenshot: mapper | A filter that shortens an order, with an example and its result -->

## Offer an API to AI agents

On the page of a service, choose **Expose as MCP**, then give the OpenAPI document of your API. Each operation becomes a
tool.

<!-- screenshot: agents | The tools of the catalog API: the two operations that read are selected -->

Only the operations that read are selected. **Table or fields** adds an [interface](ai-gateway.md#mcp-apps) to the answer.
The next page gives the address and the configuration to copy into your agent. See
[AI gateway and MCP](ai-gateway.md#exposing-an-api-in-one-click).

## Change everything at once

**Configuration** shows the whole workspace in one YAML file, the same as with `soaigctl`. Copy it to keep it in Git, or
edit it there.

<!-- screenshot: configuration | The file of the workspace, and the list of the changes before they are applied -->

1. Edit the file, or paste another one. The portal checks it as you type: each error gives its line, and a click takes you
   there.
2. Choose **Review the changes**. Nothing is applied yet.
3. Read the list: what is created, changed and deleted.
4. Choose **Apply these changes**.

An object that you remove from a section is deleted. A section that you remove whole is left alone.

### Compare two workspaces

To see what differs between production and staging, open **Configuration**, choose **Compare**, then the other workspace.
The page shows what exists in only one of them, and each setting that differs. It changes nothing. Send its address to
someone who may read both workspaces: they see the same comparison.

The type, the manager, the certificates that you added, the alerts and the status page are not compared.

## Workspaces

A workspace holds its own services, routes, consumers and plugins, for a team or an environment. Choose the gear next to
the list of workspaces to create one. Only an empty workspace can be deleted.

A route of one workspace can take the traffic of another, if both use the same host and path. To prevent it, an
administrator opens the workspace, then its tab **Domains**, and chooses what it serves:

- **All the traffic**: a route without host answers on every domain, except those of other workspaces.
- **Specific domains**: a route without host answers on all of these. The other workspaces can no longer use them.

The form of a route shows the domains of its workspace. See
[reserve hosts for a workspace](admin-api.md#reserve-hosts-for-a-workspace).

In the tab **Certificates**, an administrator adds the certificates of these domains, or turns on **Automatic certificates** to
obtain them from Let's Encrypt. The page tells when each one expires, and why one could not be obtained. See
[give a certificate to a workspace](admin-api.md#give-a-certificate-to-a-workspace).

<!-- screenshot: certificates | The certificates of a workspace: the hosts of each one, and when it expires -->

The tab **Allowed plugins** limits what a team may use. Without a choice, every plugin is allowed.
A plugin in use cannot leave the list: delete it from the workspace first.

<!-- screenshot: workspace | The plugins that a workspace may use -->

### Tell production from the rest

A new workspace has a type: **Production** or **Non-production**. The menu shows the type of the open workspace, and the lists show
production apart. To change it, or to give one to an older workspace, an administrator opens its tab **Type**.

It is a label: it changes neither the traffic nor the rights. To keep the gateways of production apart, give them
[their own cluster](deployment.md#separate-the-projects).

### Choose who to contact

In the tab **Manager**, an administrator chooses one of the users. Everyone who reads the workspace then sees their name, with a button
that opens an email to them. Soaig sends nothing by itself.

<!-- screenshot: manager | The manager of a workspace, with the button to write to them under the title -->

It is a contact, not a right: to let this person change the workspace, [give them a role](#users-and-roles).

### Publish a status page

The tab **Status page** opens a public page with the state of the services that you choose. Your customers need its link, and no account.

<!-- screenshot: status-page | The status page of a workspace: its link, its title and the services that it shows -->

It needs `SOAIG_MONITORING=on` on the control plane. Read [what it shows, and how to open it to the
public](monitoring.md#publish-a-status-page).

## Receive the problems by email

The page **Email alerts** chooses who receives an email when a problem begins and when it ends, for every workspace and for the control
plane. The tab of the same name, on the page of a workspace, does it for this workspace, and its editors can use it.

<!-- screenshot: alerts | The email alerts: one address, and the problems that deserve an email -->

The server that sends the emails is set [on the control plane](monitoring.md#receive-an-email).

## Install a plugin

The page **Marketplace** lists the plugins of the [marketplace](marketplace.md) and the ones that you installed. Choose **Install**, then a
version: the gateways load it within seconds, without a restart. **Change version** also goes back to an older one.
When a newer version works with your Soaig, the button becomes **Update**.
The buttons above the list keep one category. **More about** opens the description of a plugin, with the address where to report a problem.

<!-- screenshot: marketplace | The marketplace: the plugins to install, with their version and their publisher -->

!!! warning "Update every gateway first"
    A gateway older than 0.6.0 does not know the installed plugins, and refuses a configuration that uses them.

**Send a plugin** installs [one of yours](marketplace.md#try-your-own-plugin), from a file. A warning icon follows it in the whole portal,
because nobody certified it.

## See the settings in use

The page **System settings** shows what the control plane and each gateway read from their [`SOAIG_` variables](settings.md) when they started.
Choose a program at the top, or keep only what differs from the default values. The secrets are never shown.

<!-- screenshot: settings | The settings of the control plane: their value, and the ones that differ from the default -->

To change one, start the program again with the new value. **Copy as JSON** helps you when you ask for help.

## Users and roles

An administrator creates an account for each person in **Users**: a username, a first and a last name, an email address
and a password. The person signs in with the username or the address, and can change the password from their account.

To do without this step, choose **Let people create their own account** on the same page. People of the email domains that
you list then find **Create an account** on the sign in page, and get a workspace of their own.
[What it needs](admin-api.md#let-people-create-their-own-account).

With single sign-on, the names and the address come from the identity provider, and are read again at each sign in.

The page of a user has two tabs: **Profile**, and **Role** for their rights.

<!-- screenshot: user | The role of a user: viewer everywhere, editor in two workspaces -->

| Right | What the person can do |
| --- | --- |
| Administrator | Everything, users and workspaces included |
| Editor | Change the configuration of a workspace |
| Viewer | Read it. The forms are locked |
| No access | Nothing: the workspace does not appear |

**Every workspace** gives a general role, which the next workspaces inherit too. The role chosen in a workspace replaces it there: Lucas
reads everything, and edits only `production` and `staging`. **No access** closes one workspace to someone who sees the others.

The rights of an account that comes from the identity provider are those of its groups: the page shows them, without changing them.
Deleting a user closes their sessions and stops their tokens at once.

## Your account

Your name, at the top of the page, opens your account. You change your password there, and you create tokens for
`soaigctl`, your scripts and your agents.

<!-- screenshot: account | The account page, with two personal tokens, what they open and their end dates -->

A token has all your rights, or [only watches](monitoring.md#create-a-token-that-only-watches). It has an end date, one year away at most. Like an API key, it is shown only once.

## Who changed what

**Audit log** lists every change, with its author and its date. Nobody can edit it. Filter it by workspace, kind, name or
author: the address of the page keeps the filter, so you can send it to a colleague.

<!-- screenshot: audit | The audit log of the workspace, with the author of each change -->

**Details** shows the values before and after.

<!-- screenshot: change | The details of a change: a quota goes from 100 to 250 requests per second -->

The **History** button of each object opens the log of that object only.

## When something goes wrong

| What you see | What to do |
| --- | --- |
| The configuration is not valid | Nothing was saved. The message is next to the field to correct |
| Delete the content of the workspace first | Remove its objects, for instance with empty sections in **Configuration** |
| You may read this workspace, not change it | Ask an administrator for the editor role |
| The session has ended | Sign in again |
| Too many wrong passwords | Wait a minute. An administrator can set a new password on the page of the user |
| No gateway yet | Choose **Add a gateway**, on the page **Fleet** |
| Nobody can sign in anymore | Run `soaig-control-plane admin-link` in the container of the control plane, as [the first time](#sign-in) |

Everything the portal does goes through the [Admin API](admin-api.md). `SOAIG_PORTAL=off` on the control plane turns the
portal off.
