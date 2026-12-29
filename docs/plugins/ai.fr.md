---
title: "Plugins d'IA : MCP, fournisseurs LLM, tokens"
description: "Ouvrir vos API aux agents IA par MCP, appeler les fournisseurs de LLM avec une clé qui reste dans la gateway, et fixer des budgets."
---

# Plugins d'IA

`mcp` ouvre vos API aux agents IA, et `tool-acl` choisit les outils de chacun. Les autres vont ensemble, devant un modèle :
[AI Gateway](../ai-gateway.md#llm-gateway) montre un exemple complet. Aucun ne s'applique à tout un workspace.

## mcp

<!-- plugin: mcp -->

Vous n'avez pas à écrire ses réglages : le portail et `soaigctl tools` les font depuis un document OpenAPI, voir
[AI Gateway](../ai-gateway.md#exposer-une-api-en-un-clic).

```yaml
plugins:
  - name: orders-tools
    plugin: mcp
    service: orders
    config:
      tools:
        - name: get_order
          description: Reads an order from its number.
          path: /orders/{id}
          input_schema:
            type: object
            required: [id]
            properties:
              id: { type: integer }
```

<!-- settings: mcp -->

`view: data` montre la réponse d'un outil [en tableau ou en fiche](../ai-gateway.md#un-tableau-a-la-place-du-json).
[Prometheus](observability.md#prometheus) compte les appels de chaque outil. Ajoutez [`jwt`](access.md#jwt) ou
[`key-auth`](access.md#key-auth) : sans eux, les outils sont ouverts à tout agent qui atteint la gateway.

## tool-acl

<!-- plugin: tool-acl -->

Il a besoin de `mcp` sur la même route ou le même service, et d'un plugin qui dit qui est le client, comme
[`key-auth`](access.md#key-auth). Il n'est pas dans l'image de la gateway :
[installez-le depuis la marketplace](../marketplace.md), avec la version 0.10.0 ou une plus récente.

```yaml
plugins:
  - name: orders-rights
    plugin: tool-acl
    route: orders-tools
    config:
      everyone: [get_status]
      rules:
        - { groups: [support], tools: ["get_*", create_order] }
        - { consumers: [back-office], tools: ["*"] }
```

<!-- settings: tool-acl -->

Ici, les consumers du groupe `support` lisent et créent des commandes, `back-office` a tous les outils, et les autres seulement
`get_status`.

- Un outil qu'aucune règle ne donne est caché et refusé, comme s'il n'existait pas. Un nouvel outil reste fermé tant que vous ne
  l'ouvrez pas.
- **La route ne sert alors plus que les agents**, et refuse les appels directs à l'API avec un 403. Sinon, un client pourrait
  contourner les règles avec la même clé. Pour les clients qui appellent l'API directement, ajoutez une autre route au service, avec
  [`acl`](access.md#acl) au besoin.
- Les logs donnent le nom de l'outil refusé, dans `refused_tool`.

## secret-mask

<!-- plugin: secret-mask -->

Vos clients écrivent comme avant, et le fournisseur lit `[EMAIL_1]` là où ils ont écrit une adresse. Le plugin n'est pas dans l'image
de la gateway : [installez-le depuis la marketplace](../marketplace.md), avec la version 0.10.0 ou une plus récente.

```yaml
plugins:
  - name: llm-mask
    plugin: secret-mask
    route: llm
```

<!-- settings: secret-mask -->

| Envoyé par le client | Reçu par le modèle |
| --- | --- |
| `Refund bob@example.com on 4111 1111 1111 1111` | `Refund [EMAIL_1] on [CARD_1]` |

- Il lit tout le corps : messages, instructions, outils et leurs résultats. Une valeur garde le même nom dans toute la requête, donc
  le modèle distingue deux personnes.
- Il passe avant `llm-proxy` : les fournisseurs de secours et les caches ne voient eux aussi que les noms.
- **La réponse garde les noms.** Un agent qui a besoin de la vraie adresse pour appeler un outil ne l'a pas.
- **Il ne reconnaît pas tout.** Un mot de passe seul, le nom d'une personne, un numéro de téléphone, la clé secrète d'AWS ou le texte
  d'une image passent.
- Les logs comptent les valeurs masquées par type, dans `masked`, et ne les montrent jamais.

| Réponse | Raison |
| --- | --- |
| 400 `bad_request` | Le plugin ne peut pas lire la requête : son corps n'est pas du JSON ou est compressé, ou elle ouvre un WebSocket |
| 413 `request_too_large` | Le corps est trop gros |

## llm-proxy

<!-- plugin: llm-proxy -->

Vos applications utilisent une clé Soaig, et ne voient jamais celle du fournisseur. Elles gardent le SDK du fournisseur :
seules l'adresse et la clé changent. Les réglages de chaque fournisseur sont dans
[AI Gateway](../ai-gateway.md#fournisseurs).

```yaml
plugins:
  - name: openai
    plugin: llm-proxy
    service: openai
    config:
      format: openai
      secret: openai
      aliases: { fast: the-name-of-a-model }
```

<!-- settings: llm-proxy -->

Avec `paths`, le plugin n'a besoin ni de service ni de route, et ne prend que `providers` : la [liste des
fournisseurs](../ai-gateway.md#ce-que-soaig-cree-pour-vous), dans l'ordre où les essayer. Sur un service, il prend les autres réglages.
`fallbacks` est [dépassé](../ai-gateway.md#quand-un-fournisseur-est-en-panne) : utilisez `providers` à la place.

Seuls passent les appels dont les tokens peuvent être comptés. La clé ouvrirait aussi les fichiers et les lots de votre
compte : ceux-là sont refusés.

| Réponse | Raison |
| --- | --- |
| 403 `model_not_allowed` | Le modèle n'est pas dans `models` |
| 404 `unknown_endpoint` | La gateway ne sert pas cette adresse du fournisseur |
| 400 `bad_request` | Le corps n'est pas du JSON, ne nomme pas de modèle, contient deux fois un champ, ou `Model` à la place de `model` |
| 400 `background_not_supported` | Les tokens d'un appel en arrière-plan ne peuvent pas être comptés |
| 413 `request_too_large` | Le corps est trop gros |
| 503 `provider_key_missing` | Le fichier de `secret` est absent |

## agent-guard

<!-- plugin: agent-guard -->

Un agent qui tourne en rond dépense des tokens pour rien. Ce plugin lit l'historique que l'agent envoie à chaque appel, et
l'arrête quand le même appel revient trop souvent. Il demande `llm-proxy`.

```yaml
plugins:
  - name: guard
    plugin: agent-guard
    service: openai
    config:
      max_repeats: 5
      max_calls: 200
```

<!-- settings: agent-guard -->

- Un agent qui attend quelque chose, et demande sans cesse où cela en est, ressemble à une boucle : augmentez `max_repeats`
  pour lui.
- Quand l'historique reste chez le fournisseur, la gateway ne voit pas les boucles. Les limites de la session s'appliquent
  toujours.
- Un client peut ne pas donner sa session. Pour limiter un client, utilisez `token-budget`.

| Réponse | Raison |
| --- | --- |
| 400 `agent_loop_detected` | Le même outil a été appelé `max_repeats` fois de suite avec les mêmes arguments |
| 429 `session_limit_reached` | La session a atteint `max_calls` ou `max_tokens` |

## token-budget

<!-- plugin: token-budget -->

Chaque consumer a son propre compte : un client ne peut pas dépenser le budget des autres. Il demande `llm-proxy`.
Rattachez-le à un consumer pour donner à celui-ci un autre montant :

```yaml
plugins:
  - name: default-budget
    plugin: token-budget
    service: openai
    config:
      budgets:
        - { window: day, tokens: 500000 }
        - { window: month, tokens: 5000000 }
      alert_at: 0.8
  - name: budget-of-ann
    plugin: token-budget
    service: openai
    consumer: ann
    config:
      budgets:
        - { window: month, tokens: 20000000 }
```

<!-- settings: token-budget -->

- Un appel commencé n'est jamais coupé : le dernier peut dépasser le budget.
- `shared` demande un Redis, voir [Exploiter Soaig](../operations.md#quotas-partages-entre-gateways). Pour un budget par mois,
  choisissez-en un qui écrit sur le disque.
- Avec `weights`, un token compte selon son prix. L'entrée qui vient du cache du fournisseur coûte souvent moins cher.
- Les réponses portent `X-Token-Budget-Limit`, `X-Token-Budget-Remaining` et `X-Token-Budget-Reset`, pour le budget le plus
  proche de sa fin.

| Réponse | Raison |
| --- | --- |
| 429 `token_budget_exceeded` | Il ne reste rien. `Retry-After` donne les secondes avant la fenêtre suivante |

## llm-cache

<!-- plugin: llm-cache -->

Le fournisseur n'est pas appelé, et la réponse ne coûte aucun token. Il demande `llm-proxy`.

```yaml
plugins:
  - name: openai-cache
    plugin: llm-cache
    service: openai
    config:
      ttl: 3600
```

<!-- settings: llm-cache -->

Il aide quand la même requête revient : tests d'un agent, embeddings de documents qui n'ont pas changé. Il n'aide pas une
conversation, où chaque message fait une nouvelle requête. Une espace de plus fait aussi une nouvelle requête : Soaig ne compare
jamais ici le sens de deux prompts, donc un client ne reçoit jamais la réponse à une autre question.
[`semantic-cache`](#semantic-cache) le fait.

Les flux sont gardés aussi, et reviennent en flux. Une réponse coupée n'est jamais gardée, ni un appel où le fournisseur lance
ses propres outils, comme une recherche sur le web. Un client qui veut une nouvelle réponse envoie l'en-tête
`Cache-Control: no-cache`.

Avec `shared`, les réponses sont en clair dans Redis : protégez-le par un mot de passe et TLS. Si Redis s'arrête, les appels
continuent vers le fournisseur.

## semantic-cache

<!-- plugin: semantic-cache -->

Un agent, écrit avec LangChain par exemple, appelle le modèle plusieurs fois pour une question, et ses outils entre-temps. Soaig
garde la réponse finale : quand la question revient avec d'autres mots, l'agent la reçoit tout de suite. Rien ne change dans son
code. Il demande `llm-proxy`.

```yaml
plugins:
  - name: support-questions
    plugin: semantic-cache
    service: openai
    config:
      mode: observe
      ttl: 86400
      embeddings: { provider: openai, model: the-name-of-an-embedding-model }
      judge: { provider: openai, model: the-name-of-a-small-model }
      tools: [search_docs]
```

<!-- settings: semantic-cache -->

Il aide là où les questions reviennent : support, FAQ, recherche dans une documentation. Il ne sert presque à rien pour un agent
qui agit, ou qui lit les données d'une personne. Pour des requêtes identiques, [`llm-cache`](#llm-cache) suffit. Les deux
fonctionnent ensemble.

**Commencez par observer.** Avec `mode: observe`, le réglage par défaut, rien n'est servi : les logs et la métrique
`soaig_semantic_cache_requests_total` disent ce qui l'aurait été. Activez `log_questions` pour lire les paires de questions, puis
choisissez `mode: serve` quand elles vous conviennent.

Une question reçoit la réponse d'une autre quand tout ceci est vrai :

1. Le reste de la requête est le même : modèle, instructions, outils, options et messages précédents.
2. Ses mots sont les mêmes, ou le modèle d'`embeddings` trouve les deux questions proches.
3. Les deux contiennent les mêmes nombres et les mêmes adresses : « ventes de 2025 » n'est pas « ventes de 2026 ».
4. Si les mots diffèrent, le modèle de `judge` dit que les deux attendent la même réponse.

**Ne mettez dans `tools` que les outils dont le résultat est le même pour tous et qui ne changent rien.** La réponse d'un agent qui a
appelé un autre outil n'est jamais gardée, car la gateway connaît la clé de l'agent, pas la personne qui lui parle.

- Un juge peut se tromper. Sur 20 paires de questions écrites pour l'essai, Qwen2.5 3B n'a accepté aucune des 10 mauvaises et a
  refusé 5 des 10 bonnes.
- Les fournisseurs d'`embeddings` et de `judge` reçoivent les questions. Choisissez `ollama` pour les garder sur vos machines.
- Les tokens de ces deux modèles sont dans la métrique `soaig_semantic_cache_tokens_total`, et ne comptent dans aucun
  [`token-budget`](#token-budget).
- Chaque gateway garde jusqu'à 1 000 questions pour un agent et un client, dans sa mémoire. Un redémarrage la vide.
- L'API Responses d'OpenAI passe sans le cache.
