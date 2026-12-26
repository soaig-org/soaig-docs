---
title: "Plugins de trafic : quotas, cache, CORS, coûts"
description: "Maîtriser le trafic de vos API avec Soaig : requêtes par seconde ou par jour, cache des réponses, navigateurs, taille des corps et prix des appels."
---

# Plugins de trafic

Ils gardent votre API disponible : pas trop de requêtes, pas trop grosses, et depuis les sites que vous choisissez.
Deux autres épargnent son travail et comptent son coût : `response-cache` et `pricing`.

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

## connection-limiting

<!-- plugin: connection-limiting -->

`rate-limiting` compte les requêtes qui arrivent, ce plugin compte celles qui restent : un client qui garde ouverts beaucoup de
requêtes lentes ou de flux épuise votre API sans jamais dépasser un quota.

```yaml
plugins:
  - name: connections
    plugin: connection-limiting
    config:
      connections: 100
```

<!-- settings: connection-limiting -->

Un flux ou une connexion WebSocket compte tant qu'il est ouvert, pendant une à deux heures au plus. En HTTP/2, une connexion porte
plusieurs requêtes : chacune compte. Une adresse IPv6 est comptée avec tout son /64.

Derrière un répartiteur de charge, réglez d'abord
[`SOAIG_TRUSTED_PROXIES`](../operations.md#derriere-un-repartiteur-de-charge). Sans lui, tous les clients ont la même adresse.

| Réponse | Raison |
| --- | --- |
| 429 `too_many_connections` | L'adresse a trop de requêtes en cours |

Voir aussi comment [protéger vos API des attaques DDoS](../ddos.md).

## response-cache

<!-- plugin: response-cache -->

Votre API travaille moins, et vos clients
attendent moins.

```yaml
plugins:
  - name: catalog-cache
    plugin: response-cache
    service: catalog
    config:
      ttl: 60
```

<!-- settings: response-cache -->

Les réponses 200, 301 et 308 à un GET sont gardées. Il y a deux façons de dire combien de temps :

| Configuration | Durée de conservation d'une réponse |
| --- | --- |
| `ttl: 60` | La durée que votre API donne dans `Cache-Control` ou `Expires`, ou 60 secondes quand elle n'en donne pas |
| `ttl: 60` et `force_ttl: true` | Toujours 60 secondes, même quand votre API donne une autre durée ou répond `no-cache` |

Une réponse avec `Cache-Control: no-store` ou `private`, ou avec un cookie, n'est jamais gardée, même avec `force_ttl`. `Vary`
est toujours respecté. Le client reçoit le `Cache-Control` de votre API, sans changement.

L'en-tête de réponse `Cache-Status` dit ce qui s'est passé : `Soaig; hit` quand la réponse vient du cache.

Par défaut, une réponse ne revient qu'au client qui l'a demandée : le même consumer, avec les mêmes en-têtes `Authorization` et
`Cookie`. Quand votre API donne les mêmes réponses à tout le monde, `per_client: false` les partage. Les clients ont toujours
besoin de leur clé, et leurs quotas comptent toujours.

Un POST, PUT, PATCH ou DELETE que votre API accepte fait oublier les réponses de la même adresse, quand il passe par la même
route.

!!! warning "Quand votre API vérifie elle-même une clé"
    Si votre API lit une clé dans un autre en-tête, comme `X-API-Key`, ajoutez cet en-tête à `vary_headers`. Sans lui, un client
    pourrait recevoir la réponse d'un autre.

Chaque gateway a son propre cache, qu'un redémarrage vide. Un changement qui passe par une gateway laisse l'ancienne réponse aux
autres jusqu'à son expiration. `SOAIG_CACHE_SIZE` limite la mémoire pour toutes les réponses d'une gateway, `64m` par défaut :
une fois pleine, les réponses qui n'ont pas servi depuis le plus longtemps partent en premier.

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

## pricing

<!-- plugin: pricing -->

À utiliser pour répartir le coût d'une API entre des équipes, ou savoir ce qu'un partenaire vous doit.

```yaml
plugins:
  - name: price-of-payments
    plugin: pricing
    service: payments
    config: { price: 0.012, currency: EUR }
  - name: price-for-acme
    plugin: pricing
    service: payments
    consumer: acme
    config: { price: 0.010, currency: EUR }
```

<!-- settings: pricing -->

Ici, `acme` paie 0,010 par appel, et les autres 0,012.

Un appel compte quand votre service l'a reçu et n'a pas échoué : une réponse 4xx compte, une 5xx non. Les appels que la gateway
refuse ne comptent pas, ni ceux auxquels répond un plugin comme `mock` ou un cache. Un appel relancé compte une fois.

Lisez les coûts sur la [page Coûts du portail](../portal.md#lire-les-couts), ou demandez à l'[Admin API](../admin-api.md#etat-de-la-plateforme) du
JSON ou un fichier CSV :

```bash
curl -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  "http://localhost:8001/v1/costs?month=2026-12&workspace=default&format=csv"
```

### Fixer un budget { #cost-budget }

Certaines API coûtent cher. Donnez-leur un budget pour le mois, et choisissez ce qui se passe quand il est dépensé :

```yaml
plugins:
  - name: price-of-maps
    plugin: pricing
    service: maps
    config: { price: 0.005, currency: EUR, budget: 200, over_budget: block, alert_at: 0.8 }
```

| `over_budget` | Une fois le budget dépensé |
| --- | --- |
| `alert`, par défaut | Les appels passent encore |
| `block` | Les gateways répondent 429 avec le code `budget_exceeded` jusqu'au mois suivant, et votre service ne reçoit rien |

Soaig vous prévient quand la part `alert_at` du budget est dépensée, puis quand il l'est en entier. Avec un serveur de messagerie, les
alertes [partent par e-mail](../monitoring.md#recevoir-un-e-mail).

Le budget couvre ce que couvre le plugin : un service, une route, un consumer ou tout le workspace. Chaque appel y compte, même
quand un autre réglage lui donne un autre prix. Pour limiter une API et l'un de ses consumers, utilisez deux plugins.

Pour laisser passer les appels avant la fin du mois, augmentez le budget ou choisissez `alert`. Les gateways suivent en quelques secondes.

- Le comptage prend [5 à 6 % du débit](../performance.md#la-version-070-est-aussi-rapide-que-la-060) de la gateway, pour les appels que couvre un budget.
- Une gateway dépasse le budget du prix d'un appel au plus. Plusieurs gateways se disent ce qu'elles ont dépensé toutes les 10
  secondes, et peuvent le dépasser de ce qu'elles dépensent entre-temps.
- Quand le control plane est arrêté, chaque gateway continue avec le dernier total reçu et ses propres appels.
- Une réponse qui vient d'un cache ou de `mock` ne coûte rien, et passe encore.

### Ce que valent les chiffres

C'est une estimation, pas une facture :

- Une gateway envoie ses comptes toutes les 10 secondes, et une dernière fois quand elle s'arrête. Une gateway tuée perd les appels
  qu'elle n'avait pas encore envoyés.
- Un nouveau prix s'applique aux appels suivants. Le mois a alors une ligne pour chaque prix.
- Les mois sont en UTC, et rien n'est arrondi.
- Les coûts restent quand vous supprimez un consumer, une route ou un service. Ils partent avec leur workspace.

Le plugin a besoin du control plane. En mode autonome, seul `block` fonctionne : chaque gateway compte de son côté, depuis son démarrage.
