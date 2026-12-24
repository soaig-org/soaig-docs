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

À utiliser quand vos clients et votre API n'écrivent pas le même JSON : d'autres noms, moins de champs, un total à calculer. Un filtre
dans le langage de [jq](https://jqlang.org/manual/) dit comment passer de l'un à l'autre.

```yaml
plugins:
  - name: orders-format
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

Le client envoie cette commande, et l'API reçoit `{"id":42,"total":112.3}` :

```json
{"order": {"number": 42, "items": [{"price": 49.9, "quantity": 2}, {"price": 12.5, "quantity": 1}]}}
```

Donnez `request`, `response`, ou les deux. Le formulaire du portail exécute votre filtre sur un exemple pendant que vous l'écrivez. Un
filtre qui contient une erreur est refusé, avec sa ligne et sa colonne.

<!-- settings: data-mapper -->

- Seulement du JSON : un corps d'un autre type est refusé. Une requête sans corps passe, et les erreurs de votre API aussi.
- Un filtre donne un seul document. Pour faire une liste, mettez-la entre `[` et `]`.
- Avec `response`, le client attend la réponse entière : ni flux, ni WebSocket sur cette route.
- Quand un filtre échoue, le document d'origine n'est jamais envoyé à la place, car le filtre peut servir à en cacher une partie. Le
  client reçoit `mapping_failed`, avec le statut 422 pour sa requête et 502 pour la réponse de votre API.
- Un filtre qui prend trop de temps ou de mémoire est arrêté, avec le statut 503. Les autres requêtes continuent.
