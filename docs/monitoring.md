---
title: Monitoring and alerts
description: "Let Soaig find what is wrong: a gateway that is silent, a service that fails, a wave of attacks. By email, in Prometheus or in your AI agent."
---

# Monitoring and alerts

The control plane knows the state of every gateway, how your services answer and which attacks arrive. It can look for problems
by itself, and tell you by email, or tell Prometheus or an AI agent. All this is off by default, and needs version 0.5.0.

## Turn it on

Set `SOAIG_MONITORING=on` on the control plane. It then applies fixed rules every 10 seconds. A problem opens when two looks in a
row see it, and ends after three minutes without it.

| Severity | What it finds |
| --- | --- |
| `critical` | A cluster without any gateway online. A service whose health checks all fail, or that fails half of its requests |
| `warning` | A gateway that is silent, [saturated](operations.md#watch-the-load), or refuses its configuration |
| `warning` | A wave of attacks, attacks that the WAF only detects, ten banned addresses or more |
| `warning` | Many wrong passwords on the control plane, a gateway that is refused |
| `info` | A gateway to update, a new administrator, 90% of a token budget used |

`GET /v1/problems` lists them, and `?state=all` adds those that ended in the last seven days. Each user sees the problems of the
workspaces that they read. Wrong passwords, refused gateways and new administrators are for the administrators only.

## Create a token that only watches

Prometheus and an agent do not need to read your configuration. Give them a token with the scope `monitoring`: it opens the
problems, the metrics and the MCP server, and nothing else. Create it with the [Admin API](admin-api.md) and the token of a user:

```bash
curl http://localhost:8001/v1/me/tokens -H "Authorization: Bearer $TOKEN_OF_THE_USER" \
  -d '{"name": "agent", "scope": "monitoring", "expires_at": "2027-06-30T00:00:00Z"}'
```

!!! warning "Before you go back to an older version"
    Delete these tokens. A control plane in 0.4.0 does not know their scope, and gives them all the rights of their user.

## Receive an email

You receive one email when a problem begins, and one when it ends. Give the control plane a mail server:

| Variable | Value |
| --- | --- |
| `SOAIG_SMTP_SERVER` | Address of the server, such as `smtp.example.com:587`. It turns the monitoring on too |
| `SOAIG_SMTP_FROM` | Address that sends the emails |
| `SOAIG_SMTP_USERNAME`, `SOAIG_SMTP_PASSWORD` | Account on this server, if it asks for one |
| `SOAIG_SMTP_TLS` | `off` accepts a server without TLS, and then no password |

Then choose who receives the problems of a workspace, and from which severity. There is no form for this in the portal yet:

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default/alerts \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"addresses": ["team@example.com"], "min_severity": "critical"}'
```

`/v1/alerts` does the same for every workspace and for the control plane itself. Each new address receives a first email: it proves
that the emails leave. An empty list stops them.

When the mail server refuses the emails, only the logs of the control plane say it. When the control plane is down, no email leaves:
watch it from elsewhere, as below.

## Alert with Prometheus

[Prometheus reads the control plane](integrations.md#metrics-prometheus-and-grafana). The metric `soaig_problems` counts the open
problems by kind, severity, workspace and cluster. The second rule tells you that the control plane itself is silent:

```yaml
groups:
  - name: soaig-problems
    rules:
      - alert: SoaigProblem
        expr: sum by (kind, workspace, cluster) (soaig_problems{severity="critical"}) > 0
      - alert: SoaigControlPlaneSilent
        expr: absent(up{job="soaig-control-plane"} == 1)
        for: 2m
```

## Ask your AI agent

Set `SOAIG_MCP=on` on the control plane. It turns the monitoring on too, and opens `/mcp` on the port of the Admin API. An agent
that speaks the [Model Context Protocol](https://modelcontextprotocol.io) can then look for a cause, for example Claude Code:

```bash
claude mcp add --transport http soaig http://localhost:8001/mcp \
  --header "Authorization: Bearer $TOKEN_OF_THE_AGENT"
```

| Tool | What the agent learns |
| --- | --- |
| `list_problems` | What is wrong now |
| `get_fleet` | The state and the load of the gateways |
| `get_services` | The requests, errors and health checks of the services |
| `get_attacks` | The suspicious requests of the last 24 hours, and the banned addresses |
| `list_changes` | Who changed what, without the values |
| `get_token_budgets` | What each consumer used of its tokens |

You can ask: "Why does the service catalog fail, and what changed just before?"

- **The agent only reads.** No tool changes anything. It sees what the user of its token sees.
- **What an attacker writes is left out.** The answers leave out the paths and the fields of the requests, which could hold
  instructions for the model. You read them in the [portal](portal.md#read-what-the-waf-finds).
- **The administrator token is refused** on `/mcp`: use the token of a user.

To be told without asking, let the agent call `list_problems` on a schedule. Agents that know the extension
[Events](https://github.com/modelcontextprotocol/modelcontextprotocol), still in beta, can follow `problem.opened` and
`problem.closed`.

!!! note "Not the same as the plugin `mcp`"
    The plugin [`mcp`](plugins/ai.md#mcp) offers *your APIs* to agents, on the gateway. This server shows *Soaig itself*, on the
    private port of the control plane.
