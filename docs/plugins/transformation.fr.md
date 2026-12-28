---
title: "Plugins de transformation : en-têtes, JSON"
description: "Changer les en-têtes, les paramètres d'URL et le JSON des requêtes et des réponses, sans modifier votre API."
---

# Plugins de transformation

Ils changent les en-têtes, les paramètres et le JSON qui passent, sans modifier votre API.

## request-transformer

<!-- plugin: request-transformer -->

À utiliser pour dire à votre API ce qu'elle attend, comme une version, ou pour retirer ce qu'elle ne doit pas recevoir.

```yaml
plugins:
  - name: orders-version
    plugin: request-transformer
    route: orders
    config:
      headers:
        set: { X-Api-Version: "2" }
      query:
        remove: [debug]
```

<!-- settings: request-transformer -->

`headers` ou `query` est obligatoire. Les valeurs sont fixes : elles ne peuvent pas venir de la requête.

Depuis la version 0.10.0, `headers.add` garde les valeurs envoyées par le client et ajoute les vôtres après une virgule, alors que `headers.set`
les remplace. Une gateway plus ancienne l'ignore.

## response-transformer

<!-- plugin: response-transformer -->

À utiliser pour cacher ce que votre serveur dit de lui-même, ou pour ajouter un en-tête de sécurité à chaque réponse.

```yaml
plugins:
  - name: safe-headers
    plugin: response-transformer
    service: orders
    config:
      headers:
        remove: [X-Powered-By]
        set: { X-Content-Type-Options: nosniff }
```

<!-- settings: response-transformer -->

## data-mapper

<!-- plugin: data-mapper -->

À utiliser quand vos clients et votre API ne nomment pas les choses de la même façon, ou pour cacher une partie d'une réponse. Les
filtres s'écrivent dans le langage de [jq](https://jqlang.org/manual/).

```yaml
plugins:
  - name: order-format
    plugin: data-mapper
    route: orders
    config:
      request:
        filter: |
          {
            id: .order.number,
            total: ([.order.items[] | .price * .quantity] | add)
          }
      response:
        filter: "{ reference: .id, state: (.status | ascii_downcase) }"
```

Quand le client envoie ceci, votre API reçoit `{"id":42,"total":112.3}` :

```json
{"order": {"number": 42, "items": [{"price": 49.9, "quantity": 2}, {"price": 12.5, "quantity": 1}]}}
```

<!-- settings: data-mapper -->

Donnez `request`, `response` ou les deux. Le formulaire du [portail](../portal.md) essaie le filtre sur votre exemple pendant que vous
l'écrivez. L'Admin API fait la même chose :

```bash
curl -X POST http://localhost:8001/v1/filters/preview \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"filter": "{ reference: .id }", "input": "{\"id\": 42}"}'
```

Un filtre donne un seul document : pour faire une liste, mettez-la entre `[` et `]`. Un filtre avec une erreur est refusé, avec sa
ligne et sa colonne.

Une requête sans corps passe telle quelle, et une erreur de votre API arrive au client sans changement. Quand un filtre ne peut pas
faire son travail, le document d'origine n'est jamais envoyé à la place :

| Réponse | Raison |
| --- | --- |
| 400 `invalid_json` | Le corps du client n'est pas du JSON |
| 422 `mapping_failed` | Le corps du client ne convient pas au filtre |
| 413 `request_too_large` | Le corps du client dépasse `max_body_size` |
| 502 `mapping_failed` | La réponse de votre API n'est pas du JSON, ou ne convient pas au filtre |
| 502 `response_too_large` | La réponse de votre API dépasse `max_body_size` |
| 503 `mapping_unavailable` | Le filtre a pris plus que `timeout`, ou trop de mémoire |

!!! warning "Avec `response`, le client attend la réponse entière"
    La route n'a plus de flux ni de WebSocket, et les `fallbacks` de `llm-proxy` ne s'appliquent pas.
