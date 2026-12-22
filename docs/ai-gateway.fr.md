---
title: "Gateway LLM et MCP pour agents IA"
description: "Appelez vos fournisseurs de LLM à travers Soaig, avec un budget de tokens par consumer. Ensuite : vos API REST ouvertes aux agents IA en MCP."
---

# AI Gateway et MCP

!!! note "Ce qui marche aujourd'hui"
    La [LLM Gateway](#llm-gateway) est disponible. Les parties sur MCP décrivent la conception, voir la
    [feuille de route](roadmap.md) : des détails peuvent changer avant leur publication.

L'AI Gateway n'est pas un produit à part. C'est une famille de plugins de la même gateway : votre
authentification, vos quotas et vos journaux s'appliquent donc aussi aux agents.

## Trois façons de servir du MCP

<!-- diagram: mcp -->

| Mode | Ce qu'il fait | Pour |
| --- | --- | --- |
| Conversion | Construit des outils MCP depuis le document OpenAPI d'un service, et traduit chaque appel d'outil en requête REST | Ouvrir une API existante aux agents |
| Agrégation | Regroupe les outils de plusieurs services derrière une adresse | Proposer un catalogue par équipe ou par produit |
| Proxy | Relaie vers un serveur MCP existant en ajoutant vos règles | Encadrer des serveurs MCP tiers |

## Exposer une API en un clic

1. Dans le portail, ouvrez un service doté d'un document OpenAPI et choisissez de l'exposer en MCP.
2. Chaque opération devient un outil. Seules les opérations de lecture sont activées par défaut. Celles
   qui écrivent ou suppriment sont listées, mais c'est à vous de les activer.
3. Vérifiez la liste des outils telle qu'un agent la verra, et essayez-en un.
4. Copiez l'adresse dans votre client MCP.

La même action existe dans l'Admin API, elle peut donc être automatisée.

## Des droits pour chaque outil

Soaig décide qui peut appeler quel outil, par consumer ou par groupe. Les descriptions des outils
tiers sont épinglées : un changement que personne n'a approuvé n'est pas transmis aux agents.

## MCP Apps

[MCP Apps](https://modelcontextprotocol.io/seps/1865-mcp-apps-interactive-user-interfaces-for-mcp) est une extension
officielle de MCP. Un outil peut venir avec une interface, une petite page web que l'application de chat ouvre
dans un bac à sable, au sein de la conversation. L'utilisateur y choisit une date, remplit un formulaire ou lit
un graphique sans en sortir.

<!-- diagram: app -->

Ce que fera Soaig :

- **Transporter les interfaces** : les ressources `ui://` de vos serveurs MCP parviendront aux applications qui les
  prennent en charge.
- **Contrôler chaque action** : un clic qui appelle un outil passera par la même clé, les mêmes droits et le même
  quota qu'un appel de l'agent.

Une application qui ne prend pas en charge MCP Apps reçoit toujours la réponse en texte de l'outil.

## LLM Gateway

<!-- diagram: llm -->

Une seule adresse devant vos fournisseurs de modèles. Vos applications utilisent une clé Soaig, et les clés des
fournisseurs ne quittent jamais la gateway. Trois [plugins](plugins.md#ia), disponibles aujourd'hui, font le travail :

- **[`llm-proxy`](plugins.md#llm-proxy)** appelle le fournisseur avec sa clé et compte les tokens, flux compris.
- **[`token-budget`](plugins.md#token-budget)** donne à chaque consumer un montant de tokens par jour ou par mois.
- **[`agent-guard`](plugins.md#agent-guard)** arrête un agent qui tourne en boucle, ou dont la session est trop longue.

### Un premier modèle derrière Soaig

1. Écrivez la clé du fournisseur dans un fichier de la gateway, `/etc/soaig/secrets/default/openai`, et réglez
   `SOAIG_SECRETS_DIR=/etc/soaig/secrets`. `default` est le nom du workspace. La clé ne fait jamais partie de la
   configuration, et vous la changez sans redémarrer.
2. Décrivez le fournisseur comme un service, avec ses plugins :

```yaml
format: soaig/v1

services:
  - name: openai
    protocol: https
    host: api.openai.com
    path: /v1
    read_timeout: 600000 # a model may think for minutes

routes:
  - name: openai
    service: openai
    paths: [/openai]

plugins:
  - name: clients
    plugin: key-auth
    service: openai
    config:
      header_names: [Authorization, X-API-Key]
  - name: openai
    plugin: llm-proxy
    service: openai
    config:
      format: openai
      secret: openai
  - name: budget
    plugin: token-budget
    service: openai
    config:
      budgets:
        - { window: month, tokens: 5000000 }
```

3. Ajoutez un consumer avec une clé d'API, comme dans [Démarrer](getting-started.md).
4. Gardez le SDK du fournisseur, et changez deux réglages :

```python
client = OpenAI(base_url="https://gateway.example.com/openai", api_key=SOAIG_KEY)
```

Quand le budget est épuisé, l'appel suivant reçoit un 429, et les SDK d'OpenAI et d'Anthropic cessent d'essayer. Un
appel commencé n'est jamais coupé : le dernier peut donc dépasser le budget.

### Fournisseurs

Le format ne change pas : Soaig ne traduit pas d'un fournisseur à l'autre.

| Fournisseur | `format` | `host` et `path` du service |
| --- | --- | --- |
| OpenAI | `openai` | `api.openai.com`, `/v1` |
| Anthropic | `anthropic` | `api.anthropic.com`, sans `path` |
| Google Gemini | `openai` | `generativelanguage.googleapis.com`, `/v1beta/openai` |
| Mistral | `openai` | `api.mistral.ai`, `/v1`, avec `stream_usage: false` |
| Azure OpenAI | `openai` | `<resource>.openai.azure.com`, `/openai/v1` |
| Ollama, sur votre propre machine | `openai` | Son adresse avec le port 11434 et le protocole `http`, `/v1`, sans `secret` |
| Un autre serveur compatible avec OpenAI | `openai` | Son adresse |

Ces réglages viennent de la documentation de chaque fournisseur. Les tests automatiques utilisent un faux
fournisseur. Parmi les vrais, seul Ollama a été essayé, à la main.

!!! tip "Avec Ollama"
    Laissez `stream_usage` actif, sinon les tokens des flux ne sont pas comptés. Quand Ollama n'écoute que sur
    `127.0.0.1`, il répond 403 aux noms qu'il ne connaît pas : utilisez une adresse IP, `localhost`, ou
    `host.docker.internal` depuis Docker Desktop.

### Suivre les tokens

[Prometheus](plugins.md#prometheus) compte les tokens par route et par modèle, et mesure le temps avant la première
réponse. [OpenTelemetry](plugins.md#opentelemetry) les ajoute aux traces, et les [journaux](plugins.md#http-log) les
gardent pour chaque appel. Ces trois plugins ne gardent ni les prompts ni les réponses.

### À venir

Le repli vers un autre fournisseur après une erreur ou une limite, et des règles sur les outils qu'un agent peut appeler.
