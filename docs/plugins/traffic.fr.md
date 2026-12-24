---
title: "Plugins de trafic : quotas, CORS, taille, mock"
description: "Maîtriser le trafic de vos API avec Soaig : requêtes par seconde ou par jour, taille des corps, navigateurs et réponses fixes."
---

# Plugins de trafic

Ils gardent votre API disponible : pas trop de requêtes, pas trop grosses, et depuis les sites que vous choisissez.

## cors

<!-- plugin: cors -->

Un navigateur ne laisse pas une page lire une API d'un autre domaine, sauf si cette API est d'accord. Ce plugin donne
l'accord, et répond aux requêtes préliminaires à la place de votre API.

```yaml
plugins:
  - name: website
    plugin: cors
    service: orders
    config:
      origins: ["https://app.example.com"]
      credentials: true
```

<!-- settings: cors -->

La gateway ne refuse pas les autres origines : elle n'envoie pas les en-têtes CORS, et le navigateur bloque la page. Pour
refuser un client, utilisez [`key-auth`](access.md#key-auth) ou [`jwt`](access.md#jwt).

## request-size-limiting

<!-- plugin: request-size-limiting -->

À utiliser là où les petits corps sont la règle, comme une connexion ou une recherche.

```yaml
plugins:
  - name: small-orders
    plugin: request-size-limiting
    route: orders
    config:
      max_bytes: 65536
```

<!-- settings: request-size-limiting -->

La [limite du service](../operations.md#taille-maximale-des-requetes) s'applique dans tous les cas : ce plugin ne peut que
descendre en dessous.

| Réponse | Raison |
| --- | --- |
| 413 `request_too_large` | Le corps dépasse `max_bytes` |
| 411 `length_required` | La gateway ne peut pas connaître la taille du corps avant de le lire |

## rate-limiting

<!-- plugin: rate-limiting -->

Il protège votre API d'un client qui demande trop, et donne à chacun son quota. Les fenêtres glissent : un client ne peut pas
utiliser deux quotas du jour autour de minuit.

```yaml
plugins:
  - name: orders-quota
    plugin: rate-limiting
    route: orders
    config:
      limits:
        - { window: second, limit: 20 }
        - { window: day, limit: 10000 }
```

<!-- settings: rate-limiting -->

- `header_name` est obligatoire quand `by` vaut `header`.
- Un quota posé sur un service est commun à toutes ses routes.
- `shared` demande un Redis, voir [Exploiter Soaig](../operations.md#quotas-partages-entre-gateways).
- Les réponses portent `RateLimit-Limit`, `RateLimit-Remaining` et `RateLimit-Reset`, pour la limite à laquelle il reste le
  moins de requêtes.

| Réponse | Raison |
| --- | --- |
| 429 `rate_limited` | Une limite est atteinte. `Retry-After` donne les secondes à attendre. La requête refusée n'est pas comptée |

## mock

<!-- plugin: mock -->

À utiliser pour travailler sur une application avant que son API existe.

```yaml
plugins:
  - name: orders-mock
    plugin: mock
    route: orders
    config:
      body: '{"id": 42, "status": "shipped"}'
      delay: 200
```

<!-- settings: mock -->

Il passe en dernier : l'authentification, les quotas et CORS s'appliquent toujours. Chaque route donne une seule réponse. Les
statuts 204, 205 et 304 n'acceptent pas de `body`.
