---
title: "Plugins d'IA : MCP, fournisseurs LLM, tokens"
description: "Ouvrir vos API aux agents IA par MCP, appeler les fournisseurs de LLM avec une clé qui reste dans la gateway, et fixer des budgets."
---

# Plugins d'IA

`mcp` ouvre vos API aux agents IA. Les trois autres vont ensemble, sur un service qui appelle un modèle :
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
