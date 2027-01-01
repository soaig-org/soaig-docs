---
title: "API gateway: the answers for a CISO"
description: "Sovereignty, SBOM, the guides of ANSSI, logs, security fixes: what Soaig does by default, what you set, and what is planned."
---

# For the CISO

You have to say yes or no to Soaig. Here is what someone in charge of security usually asks, with the answer to each point: what is in place
**by default**, what is **for you to set**, and what is **planned**.

!!! warning "Not for production before version 1.0"
    Until then, try Soaig and tell us what is missing. No third party has audited it, and it has no security certification.

<div class="soaig-facts" markdown>
<div markdown="span">**On your servers** [no service of Soaig](#keep-control-of-your-data) between your clients and your APIs</div>
<div markdown="span">**An SBOM** in each image, [read with one command](#know-what-the-software-is-made-of)</div>
<div markdown="span">**Without Internet** [a closed network](#work-in-a-closed-network) is enough, firewall included</div>
<div markdown="span">**A WAF** [rules of OWASP and your own](#stop-the-attacks)</div>
<div markdown="span">**OpenSSF badge** [best practices, level "passing"](#judge-how-it-is-developed)</div>
<div markdown="span">**Open source** under the Apache 2.0 license, [without a paid edition](#be-able-to-leave)</div>
</div>

## Keep control of your data

*"Where does our data go, and who do we depend on?"*

Soaig is software that you install on your servers, in the country and with the hosting company of your choice. It is not a service: the
traffic, the keys and the logs do not go through us.

- **By default**: no account to open with us, no license key, no usage statistics. A gateway only calls your APIs and what you set. The control
  plane asks GitHub once a day whether a newer version exists. This request says nothing of your installation, but GitHub sees the address it
  comes from.
- **For you to set**: `SOAIG_UPDATE_CHECK=off` stops this request.

### What depends on a third party

The code, the images and this site are on GitHub, an American company. Other services are optional. Soaig can run without any of them:

| Third party | When | How to do without it |
| --- | --- | --- |
| GitHub, for the images | When you install and update | [Copy them](#work-in-a-closed-network) to your registry |
| GitHub, for the plugins | When an administrator installs one | A folder on your network, with `SOAIG_MARKETPLACE`. The signatures are checked there too |
| GitHub, for the new versions | Once a day | `SOAIG_UPDATE_CHECK=off` |
| Let's Encrypt, in the United States | Only if a workspace asks for automatic certificates | [Your certificates](admin-api.md#your-certificate), or your ACME authority with `SOAIG_ACME_DIRECTORY` |
| AbuseIPDB, in the United States | Only if you turn it on in [`ban`](plugins/security.md#ban) | Nothing to do: the option is off by default |
| LLM providers | Only with the [LLM gateway](ai-gateway.md#llm-gateway) | Mistral, a French company, or your own models with Ollama |
| Countries of the addresses | Never | Nothing to do: [`geoip`](plugins/security.md#geoip) reads a file on the gateway |

Your ACME authority must accept an account without an identifier given in advance: Soaig cannot present one yet.

### Work in a closed network

We ran Soaig 0.12.0 on a network without any access to the Internet: the gateway received its configuration, and the firewall, installed from a
folder, blocked an attack.

On a machine that has access to the Internet, copy the images to your registry, then the plugins to a folder:

```bash
for image in soaig-gateway soaig-control-plane; do
  docker buildx imagetools create --tag registry.example.com/$image:0.12.0 \
    ghcr.io/soaig-org/$image:0.12.0
done
soaigctl plugin download --output marketplace --soaig 0.12.0 waf siem ban
```

The copy keeps the digest of the image and its SBOM. [Check the signature](#check-the-origin) before you copy: it stays in the original
registry. Then give the folder to the control plane:

```bash
SOAIG_MARKETPLACE=/etc/soaig/marketplace
SOAIG_UPDATE_CHECK=off
```

## Know what the software is made of

*"Does the vulnerability published this morning affect us?"*

Each published image holds its **SBOM**, the list of its components with their versions, in the SPDX format. One command reads it, without
running the image:

```bash
docker buildx imagetools inspect ghcr.io/soaig-org/soaig-gateway:0.12.0 \
  --format '{{ json (index .SBOM "linux/amd64").SPDX }}' > soaig-gateway.spdx.json
```

Do the same with `soaig-control-plane`, and with `linux/arm64`. Give the file to your scanner, or print the list:

```bash
jq -r '.packages[] | "\(.name) \(.versionInfo)"' soaig-gateway.spdx.json
```

- **By default**: the SBOM lists the packages of the system, nginx, OpenSSL and the Go modules. The published images are scanned every day for
  critical and high vulnerabilities that have a fix.
- **What it does not list**: the JavaScript libraries of the portal, and the libraries of OpenResty such as LuaJIT and PCRE2. They are in
  [`THIRD_PARTY.md`](https://github.com/soaig-org/soaig-core/blob/main/THIRD_PARTY.md), without their version.
- **Planned**: an SBOM that holds them, an SBOM for each plugin package, and the files to download with each version.

### Check the origin

Each image is signed when it is published, without a key to keep. With [cosign](https://github.com/sigstore/cosign) 3:

```bash
cosign verify ghcr.io/soaig-org/soaig-gateway:0.12.0 \
  --certificate-identity https://github.com/soaig-org/soaig-core/.github/workflows/release.yml@refs/tags/v0.12.0 \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

The command fails if the image does not come from the publication of this version. The image also holds the proof of its build, in the SLSA
format. The plugins have [their own signature](marketplace.md), which the control plane and each gateway check.

## Follow the guides of ANSSI

*"Does it follow the guides of ANSSI, the French cybersecurity agency?"*

We compared the code of 0.12.0 with the guides that the agency publishes, in French. This reading is ours: it is not an audit, not a
certification and not an opinion of ANSSI.

| Guide | By default | For you to set | Planned |
| --- | --- | --- | --- |
| [TLS](https://messervices.cyber.gouv.fr/documents-guides/anssi-guide-recommandations_de_securite_relatives_a_tls-v1.2.pdf) | TLS 1.3 and 1.2 only, forward secrecy, no 0-RTT | A certificate, and TLS 1.3 alone if your clients allow it | The order of the ciphers chosen by the gateway |
| [Cryptographic mechanisms](https://messervices.cyber.gouv.fr/documents-guides/anssi-guide-mecanismes-crypto-3.00.pdf) | AES-256-GCM for the stored keys, hybrid post-quantum key exchange | Certificates with keys of 384 bits, or RSA of 3072 bits | Internal keys of 384 bits, as the [notice of December 2026](https://cyber.gouv.fr/actualites/courbes-elliptiques-et-transition-post-quantique/) asks |
| Authentication and passwords | 12 characters or more, 15 for the administrators, common passwords refused, five attempts a minute for each account, [a second factor](admin-api.md#two-factor-authentication) | | |
| [OpenID Connect](https://messervices.cyber.gouv.fr/documents-guides/anssi-guide-recommandations_pour_la_securisation_de_la_mise_en_oeuvre_du_protocole_openid_connect-v1.0.pdf) | Authorization code, `state`, `nonce` and PKCE | [Your identity provider](admin-api.md#single-sign-on) | |
| Secure administration | Personal accounts, roles, separate ports, no sign-in from another machine in HTTP, end of the sessions that nobody uses | HTTPS, allowed addresses, dedicated network | |
| [Logging](https://messervices.cyber.gouv.fr/documents-guides/anssi-guide-recommandations_securite_architecture_systeme_journalisation.pdf) | Logs in JSON, a line for each sign-in, each change kept with its author for a year | [Events sent to your SIEM](siem.md), another retention time | |
| [Docker containers](https://messervices.cyber.gouv.fr/documents-guides/docker_fiche_technique.pdf) | No root, base images pinned by digest. In our Compose file: [read only, no capability, with limits](#harden-the-installation) | Limits that fit your traffic | |

## Stop the attacks

*"Is there an application firewall, and can we write our own rules?"*

The [WAF](waf.md) of Soaig is an official plugin. It runs in your gateways: no request goes to a third party to be inspected.

- **By default**: nothing is inspected until you turn the plugin on.
- **For you to set**: an administrator installs it from the [marketplace](marketplace.md), then turns it on for the routes to protect. It
  applies the [OWASP Core Rule Set](https://coreruleset.org): SQL injections, scripts, hidden commands, scanners. It first detects, then
  blocks when you decide. You set how strict it is, and ignore a rule that disturbs a harmless request.
- **Your own rules**: written by hand, in the portal or in YAML, beside the ones of OWASP. A rule looks at the path, a parameter, a header, a
  cookie, the body, the method or the address of the client, with [several
  conditions](plugins/security.md#combine-several-conditions) if needed.

For example, a rule can cover a vulnerability of one of your APIs until it is fixed, or keep a part of the API for your network:

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      mode: block
      rules:
        - name: admin-outside-the-office
          conditions:
            - { field: REQUEST_FILENAME, operator: starts_with, values: [/admin] }
            - field: CLIENT_IP
              operator: in_range
              values: [10.0.0.0/8]
              not: true
```

An address outside `10.0.0.0/8` then gets a `403` on `/admin`. Each attack found goes to the logs, to the page Security of the portal, and to
your SIEM if you connected it. [`ban`](plugins/security.md#ban) blocks an address that insists.

The WAF does not read the answers of your APIs, the messages of a WebSocket or the gRPC calls. [Its limits and its
cost](waf.md#what-it-does-not-do).

## Limit who administers

*"Who can change the configuration, and how do we remove an access?"*

- **By default**: each person has an account, and a role for each workspace. A right that you remove is gone at once, and a session lasts 12
  hours at most, or ends after 30 minutes without activity. Everyone who has a password also gives a
  [second factor](admin-api.md#two-factor-authentication).
- **For you to set**: the sign-in with [your identity provider](admin-api.md#single-sign-on), and other times for the sessions. `SOAIG_ADMIN_ALLOWED_IPS` limits the addresses that can reach
  the administration. Do not set `SOAIG_ADMIN_TOKEN`: it has every right and names nobody.
- **If you update**: an installation created before 0.13.0 keeps its former rules. The [update page](operations.md#update) says how to get
  the new ones.

## See what happens

*"Will my SOC see an attack, and know who changed what?"*

- **By default**: the gateway writes one line of JSON for each request. The audit log keeps the author of each change, before and after. The API
  can neither change it nor delete it.
- **For you to set**: [the events sent to your SIEM](siem.md), in the OCSF format: attacks, refused accesses, sign-ins that worked or failed,
  changes. These events never hold a body, a parameter or a key.
- **Yours**: how long you keep the logs of the containers, in the tool that collects them.

For your GDPR records, here is the personal data that Soaig keeps:

| Where | What | How long |
| --- | --- | --- |
| Access log of the gateway | Address of the client, method, host, path without parameters, name of the consumer | As long as you keep the logs. `SOAIG_ACCESS_LOG=off` stops it |
| Page Security of the portal | Address of the clients that sent a suspicious request | One day |
| Database of the control plane | Name, email and roles of the people who administer | Until the account is deleted |
| Audit log | Author of each change | One year, or the time that you choose |

A path can hold personal data if your API puts some in its addresses. In front of an AI model, the plugin
[`secret-mask`](plugins/ai.md#secret-mask) replaces the emails, the keys and the card numbers.

## Contain an intrusion

*"If one part is compromised, what happens to the rest?"*

- **By default**: the exposed gateways never serve the administration. They refuse a configuration or a plugin of the marketplace whose
  signature is not valid, even from the control plane. A stolen gateway is [cut off](deployment.md#refuse-a-stolen-gateway) in less than 20
  seconds.
- **For you to set**: separate [clusters](deployment.md#separate-the-projects) for the projects that must share nothing, and
  [hosts reserved](admin-api.md#reserve-hosts-for-a-workspace) for each workspace.

[Security by design](security.md) explains each protection, and its [known limits](security.md#known-limits). The flows and the ports to open are
in the [architecture](architecture.md#the-connections-to-open).

## Harden the installation

*"What should we check before we open the gateway?"*

The containers run without root, and the image of the control plane has no shell. The [Compose file](compose.yaml) of the
[quick start](getting-started.md) gives them a read-only file system, no capability, no way to gain privileges, and limits of memory and
processes. Adjust these limits to [your traffic](sizing.md). In Kubernetes, the [Helm chart](deployment.md#install-the-chart) sets the
read-only file system and removes the capabilities too. Then check:

| Point | Setting |
| --- | --- |
| Only the ports 8000 and 8443 are open to the Internet | [Connections to open](architecture.md#the-connections-to-open) |
| The administration uses HTTPS, on a private network | A TLS proxy, or `SOAIG_ADMIN_TLS_LISTEN` |
| The link to the database is encrypted | `sslmode=verify-full` in `SOAIG_DATABASE_URL` |
| The one to Redis too, if you use it | An address in `rediss://` |
| The firewall blocks | [`waf`](waf.md) in the mode `block`, after some time in the mode `detect` |
| The keys of the control plane are protected and saved | [Its folder](security.md#known-limits), with the database |
| Nobody tries unsigned plugins | `SOAIG_PLUGINS` without `uploaded`, its default value |

## Fix the vulnerabilities

*"What happens when a vulnerability is found?"*

- **Report it**: with the [private form](https://github.com/soaig-org/soaig-core/security/advisories/new) of GitHub, never in an issue.
- **Our goals**, which are not a contract: a first answer in 3 working days, the severity assessed in 10 working days, and a fix in 30 days for a
  critical or high one.
- **Supported versions**: before 1.0, only the last version receives fixes. So plan to [update](operations.md#update) often.
- **Be told**: the portal announces the new versions. In a closed network, follow
  [the ones of soaig-core](https://github.com/soaig-org/soaig-core/releases).

## Judge how it is developed

*"Does the project follow recognized practices?"*

[OpenSSF](https://openssf.org), the foundation for the security of open source, offers two public measures. The links show their state of the
day:

- **[OpenSSF Best Practices badge](https://www.bestpractices.dev/projects/18928)**: level "passing", the first of three, since 28 December
  2026. The project answers the list of criteria itself, and its answers are public.
- **[OpenSSF Scorecard](https://scorecard.dev/viewer/?uri=github.com/soaig-org/soaig-core)**: 6.9 out of 10 on 31 December 2026, a score
  computed by a tool. It is at its maximum for the pinned dependencies, the permissions of the automation and the absence of known
  vulnerabilities. The project mostly loses points because it is recent, because nobody but its maintainer reviews the changes, and because its
  releases have no signature attached on GitHub.

These measures are about [soaig-core](https://github.com/soaig-org/soaig-core), the repository of the gateway and of the control plane. They do
not replace an audit.

## Be able to leave

*"What if the project stops, or if we change our mind?"*

- **The code is yours too**: everything is under the Apache 2.0 license, without a paid edition. You can keep it, change it and build it again.
- **So is your data**: the configuration of a workspace is written as [one YAML file](portal.md#change-everything-at-once), and the rest is in
  your PostgreSQL. It only holds hashes of the API keys: nobody can read them again.
- **A failure does not stop everything**: a gateway keeps serving when the control plane or the database stops.
- **The project is young**: it has [one maintainer](https://github.com/soaig-org/.github/blob/main/GOVERNANCE.md), and no support contract
  exists.

## Answer to the regulations

*"Does it comply with NIS 2 and GDPR?"*

These texts apply to your organization, not to software. No product makes you compliant. Soaig helps on some points:

| Your obligation | What Soaig brings |
| --- | --- |
| Control the accesses | Accounts, roles, second factor, single sign-on |
| Detect and report an incident | Attacks and sign-ins sent to your SIEM |
| Control your suppliers | SBOM, signatures, open code, works without Internet |
| Encrypt | TLS to the clients and to your APIs, mTLS between gateway and control plane |
| Keep going | Gateways that work alone, [backup and restore](getting-started.md#on-a-server) |

## A question without an answer here?

Tell us what would stop you from saying yes, in an [issue](https://github.com/soaig-org/soaig-docs/issues). For a vulnerability, use the private
form.
