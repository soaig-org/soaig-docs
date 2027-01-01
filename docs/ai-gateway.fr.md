---
title: "Gateway LLM et MCP pour agents IA"
description: "Appelez vos fournisseurs de LLM à travers Soaig, avec un budget de tokens par consumer. Vos API REST ouvertes aux agents IA en MCP."
---

# AI Gateway et MCP

!!! note "Ce qui marche aujourd'hui"
    La [LLM Gateway](#llm-gateway) et la [conversion d'une API REST en MCP](#exposer-une-api-en-un-clic), avec
    [une interface pour ses réponses](#un-tableau-a-la-place-du-json), sont disponibles. Les parties marquées comme
    prévues décrivent la conception, voir la [feuille de route](roadmap.md) : des détails peuvent changer avant leur
    publication.

L'AI Gateway n'est pas un produit à part. C'est une famille de plugins de la même gateway : votre
authentification, vos quotas et vos journaux s'appliquent donc aussi aux agents.

## Trois façons de servir du MCP

<!-- diagram: mcp -->

| Mode | Ce qu'il fait | Pour | État |
| --- | --- | --- | --- |
| Conversion | Construit des outils MCP depuis le document OpenAPI d'un service, et traduit chaque appel d'outil en requête REST | Ouvrir une API existante aux agents | Disponible |
| Agrégation | Regroupe les outils de plusieurs services derrière une adresse | Proposer un catalogue par équipe ou par produit | Prévu |
| Proxy | Relaie vers un serveur MCP existant en ajoutant vos règles | Encadrer des serveurs MCP tiers | Prévu |

## Exposer une API en un clic

1. Dans le portail, ouvrez un service et choisissez **Exposer en MCP**.
2. Donnez son document OpenAPI 3. Chaque opération devient un outil. Seules les opérations de lecture sont choisies.
   Celles qui écrivent ou suppriment sont listées, mais c'est à vous de les choisir.
3. Copiez dans votre agent la configuration que la page affiche :

```json
{
  "mcpServers": {
    "orders": {
      "type": "http",
      "url": "https://gateway.example.com/orders/mcp",
      "headers": { "X-API-Key": "YOUR_KEY" }
    }
  }
}
```

Les agents se connectent à `/mcp`, sous le chemin de la route. Soaig traduit chaque appel d'outil en requête vers votre
API, sur la même route : la clé, les quotas et les journaux s'appliquent, et un outil n'atteint jamais ce que son client
ne pourrait pas appeler directement.

!!! warning "Demandez d'abord une clé"
    Une route sans [authentification](plugins/access.md) est ouverte à tout agent qui atteint la gateway. Le portail
    vous avertit.

### La même chose depuis Git

`soaigctl tools orders openapi.yaml` écrit le plugin [`mcp`](plugins/ai.md#mcp) du service `orders`, prêt pour votre
fichier déclaratif. Un outil demande peu de choses :

```yaml
format: soaig/v1

services:
  - name: orders
    host: orders.internal
    port: 8080

routes:
  - name: orders
    service: orders
    paths: [/orders]

plugins:
  - name: clients
    plugin: key-auth
    service: orders
  - name: orders-mcp
    plugin: mcp
    service: orders
    config:
      tools:
        - name: getOrder
          description: Reads an order, with its lines and its delivery.
          path: /orders/{id}
          input_schema:
            type: object
            required: [id]
            properties:
              id: { type: string }
```

Le modèle choisit ses outils d'après leurs descriptions : relisez-les, et dites quand utiliser chaque outil.

### Les agents qui peuvent se connecter

Soaig accepte les versions `2026-07-28`, `2025-11-25` et `2025-06-18` de MCP, par HTTP. L'agent doit pouvoir envoyer une
clé dans un en-tête, ou connecter les personnes par OAuth auprès de votre fournisseur d'identité. Une route peut aussi ne
rien demander, pour des données que tout le monde peut lire.

[Connecter ChatGPT, Claude et Gemini](connect-ai-apps.md) dit ce que chaque application accepte, avec les étapes.

## Des droits pour chaque outil

Aujourd'hui, un client peut appeler tous les outils activés de la route. Pour offrir d'autres outils à un autre groupe,
créez une seconde route avec ses propres plugins `mcp` et [`acl`](plugins/access.md#acl).

Prévu : des droits pour chaque outil, par consumer ou par groupe. Les descriptions des outils tiers seront épinglées :
un changement que personne n'a approuvé ne sera pas transmis aux agents.

## MCP Apps

[MCP Apps](https://modelcontextprotocol.io/seps/1865-mcp-apps-interactive-user-interfaces-for-mcp) est une extension
officielle de MCP. Un outil peut venir avec une interface, une petite page web que l'application de chat ouvre
dans un bac à sable, au sein de la conversation.

### Un tableau à la place du JSON

Soaig fournit une première interface, pour les API qui n'en ont pas. Dans la page **Exposer en MCP** du portail,
choisissez-la pour un outil. Dans un fichier déclaratif, c'est une ligne, `view: data` :

```yaml
tools:
  - name: listOrders
    description: Lists the orders, the most recent first.
    path: /orders
    view: data
```

L'application de chat affiche alors une liste sous forme de tableau que l'utilisateur peut trier, et un objet sous forme
de fiche. La page suit le thème de l'application, ne charge rien d'ailleurs et ne fait que lire : elle ne change rien
dans votre API.

### Vos propres interfaces

Prévu : l'utilisateur choisit une date, remplit un formulaire ou lit un graphique sans sortir de la conversation.

<!-- diagram: app -->

- **Votre page sur votre outil** : vous attacherez une interface à un outil de votre API.
- **Transporter les interfaces** : les ressources `ui://` de vos serveurs MCP parviendront aux applications qui les
  prennent en charge.
- **Contrôler chaque action** : un clic qui appelle un outil passera par la même clé, les mêmes droits et le même
  quota qu'un appel de l'agent.

Une application qui ne prend pas en charge MCP Apps reçoit toujours la réponse en texte de l'outil.

## LLM Gateway

<!-- diagram: llm -->

Une seule adresse devant vos fournisseurs de modèles. Vos applications utilisent une clé Soaig, et les clés des
fournisseurs ne quittent jamais la gateway. Six [plugins](plugins/ai.md), disponibles aujourd'hui, font le travail :

- **[`llm-proxy`](plugins/ai.md#llm-proxy)** appelle le fournisseur avec sa clé et compte les tokens, flux compris.
- **[`token-budget`](plugins/ai.md#token-budget)** donne à chaque consumer un montant de tokens par jour ou par mois.
- **[`llm-cache`](plugins/ai.md#llm-cache)** redonne la réponse à une requête identique, sans la payer deux fois.
- **[`semantic-cache`](plugins/ai.md#semantic-cache)** redonne à un agent la réponse à une question déjà posée avec d'autres mots.
- **[`agent-guard`](plugins/ai.md#agent-guard)** arrête un agent qui tourne en boucle, ou dont la session est trop longue.
- **[`secret-mask`](plugins/ai.md#secret-mask)** masque emails, clés et numéros de carte avant qu'un modèle ne les reçoive.

### Un premier modèle derrière Soaig

1. Écrivez la clé de chaque fournisseur dans un fichier de la gateway, comme `/etc/soaig/secrets/default/openai`, et réglez
   `SOAIG_SECRETS_DIR=/etc/soaig/secrets`. `default` est le nom du workspace. La clé ne fait jamais partie de la
   configuration, et vous la changez sans redémarrer.
2. Nommez vos fournisseurs, dans l'ordre où les essayer, et un chemin. Le budget est facultatif :

```yaml
format: soaig/v1

plugins:
  - name: llm
    plugin: llm-proxy
    paths: [/llm]
    config:
      providers:
        - provider: openai
          models: { fast: a-model-of-openai }
        - provider: mistral
          models: { fast: a-model-of-mistral }
  - name: budget
    plugin: token-budget
    route: llm
    config:
      budgets:
        - { window: month, tokens: 5000000 }
```

3. Ajoutez un consumer avec une clé d'API, comme dans [Démarrage rapide](getting-started.md).
4. Gardez le SDK du fournisseur, et changez deux réglages :

```python
client = OpenAI(base_url="https://gateway.example.com/llm", api_key=SOAIG_KEY)
```

Quand le budget est épuisé, l'appel suivant reçoit un 429, et les SDK d'OpenAI et d'Anthropic cessent d'essayer. Un
appel commencé n'est jamais coupé : le dernier peut donc dépasser le budget.

### Ce que Soaig crée pour vous

Jusqu'à la version 0.4.0, un fournisseur demandait un service, une route et son authentification. Depuis la version 0.5.0, le
plugin les apporte, et ils le suivent : désactivé, ses chemins répondent 503, et supprimé, il ne reste rien.

- **Les adresses.** Soaig connaît `openai`, `anthropic`, `mistral`, `gemini` et `ollama`. Pour un autre serveur ou une autre
  adresse, créez un service et donnez son nom comme `provider`. Un service nommé `openai` remplace celui que Soaig connaît.
- **L'ordre.** Le premier fournisseur de la liste qui a le modèle répond, et le suivant prend le relais
  [quand il est en panne](#quand-un-fournisseur-est-en-panne). Avec plusieurs fournisseurs, `models` dit lequel a quel modèle.
- **La clé des clients.** Personne n'appelle sans clé Soaig. Pour choisir ses options, écrivez votre propre
  [`key-auth`](plugins/access.md#key-auth) avec `route: llm`. Avec `enabled: false`, les chemins sont ouverts à tous. Un
  [`jwt`](plugins/access.md#jwt) sur cette route ou sur tout le trafic remplace les clés.
- **Les autres plugins.** La route porte le nom du plugin : donnez `route: llm` à un quota ou à un budget.
- **Les deux formats.** Le SDK d'Anthropic utilise la même adresse, et atteint `anthropic` ou `ollama`.

Dans le portail, choisissez `llm-proxy` dans les plugins, un chemin et vos fournisseurs. La page montre ensuite ce qui a été
créé, et nomme les fichiers de clés qu'une gateway ne trouve pas.

### Sur votre propre service

Le plugin marche aussi sur un service que vous écrivez. Utilisez-le pour votre propre serveur, ou pour des réglages différents
d'un consumer à l'autre :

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
```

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

### Quand un fournisseur est en panne

Le fournisseur suivant de la liste `providers` qui a le modèle répond. Chacun est un fournisseur que Soaig connaît, ou un service,
qui n'a pas besoin de route. Ici, un service nommé `openai` sert seulement à raccourcir l'attente avant d'essayer `mistral` :

```yaml
services:
  - { name: openai, protocol: https, host: api.openai.com, path: /v1, read_timeout: 60000 }

plugins:
  - name: openai
    plugin: llm-proxy
    paths: [/openai]
    config:
      providers:
        - provider: openai
          models: { fast: a-model-of-openai }
        - provider: mistral
          models: { fast: a-model-of-mistral }
```

Soaig appelle le fournisseur suivant quand le précédent est injoignable, trop lent, refuse la clé de la gateway, ou répond qu'il
est surchargé. Votre application ne change rien.

- **Un seul format.** Un fournisseur qui parle le format d'OpenAI est remplacé par un autre qui le parle, et de même pour
  Anthropic.
- **Modèles.** `models` donne le modèle à utiliser à la place de celui que le client a demandé. Un modèle absent de cette liste
  n'y est pas essayé.
- **Avant la réponse seulement.** Quand une réponse a commencé, une panne la coupe.
- **Attente.** Un fournisseur qui reste muet fait attendre chaque requête pendant son `read_timeout` : baissez-le si vos modèles
  répondent vite.
- **Vos données.** Les prompts partent vers chaque fournisseur essayé. Ne citez que ceux qui ont le droit de les recevoir.

La [page du plugin](https://github.com/soaig-org/soaig-marketplace/blob/main/plugins/llm-proxy/README.md#when-a-provider-fails) donne les
appels qui restent chez le premier fournisseur, comme les embeddings. Seuls de faux fournisseurs ont servi aux essais.

!!! warning "Le réglage `fallbacks` est dépassé"
    Sur un service, `fallbacks` cite les autres fournisseurs. Il fonctionne jusqu'à la version 1.0, qui le retire : utilisez
    `providers` à la place.

### Suivre le budget de chaque consumer

Depuis la version 0.5.0, la page [**Budgets de tokens**](portal.md#suivre-les-budgets-de-tokens) du portail montre ce que chaque
consumer a consommé et ce qui lui reste. L'Admin API donne la même chose, pour toutes les gateways réunies :

```bash
curl -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  "http://localhost:8001/v1/token-budgets?workspace=default&consumer=ann"
```

```json
{"items": [{"workspace": "default", "consumer": "ann", "plugin_id": "…", "window": "month", "limit": 5000000, "used": 1250000,
  "remaining": 3750000, "resets_at": "2027-02-01T00:00:00Z", "shared": true, "last_used_at": "2027-01-14T09:12:40Z"}]}
```

Un consumer lit ses propres budgets avec sa clé, à l'adresse `/token-budget` sous le chemin de la route. Cet appel ne consomme aucun
token, et marche même quand il ne reste rien :

```bash
curl -H "Authorization: Bearer $SOAIG_KEY" https://gateway.example.com/llm/token-budget
```

- Donnez à chaque utilisateur un consumer et une clé : chacun a alors son budget et sa consommation.
- Pour limiter ce que chacun dépense plutôt que ses tokens, donnez [un prix à vos modèles](plugins/traffic.md#consumer-budget).
- La liste arrive avec les [rapports des gateways](settings.md), toutes les 5 secondes par défaut, et ne montre que le jour et le mois en cours.
- Un consumer apparaît après son premier appel du jour ou du mois.
- Avec plusieurs gateways, réglez `shared: true` dans le plugin : elles
  [comptent ensemble](operations.md#quotas-partages-entre-gateways). Sinon, chacune compte de son côté, et un consumer peut
  dépasser sa limite.

### Suivre les tokens

[Prometheus](plugins/observability.md#prometheus) compte les tokens par route et par modèle, et mesure le temps avant la première
réponse. [OpenTelemetry](plugins/observability.md#opentelemetry) les ajoute aux traces, et les [journaux](plugins/observability.md#http-log) les
gardent pour chaque appel. Ces trois plugins ne gardent ni les prompts ni les réponses.

### À venir

Des règles sur les outils qu'un agent peut appeler.
