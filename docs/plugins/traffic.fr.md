---
title: "Plugins de trafic : quotas, cache, CORS, coûts"
description: "Maîtriser le trafic de vos API avec Soaig : requêtes par seconde ou par jour, cache des réponses, navigateurs, taille des corps et prix des appels."
---

# Plugins de trafic

Ils gardent votre API disponible : pas trop de requêtes, pas trop grosses, et depuis les sites que vous choisissez.
Deux autres épargnent son travail et comptent son coût : `response-cache` et `pricing`. `redirect` envoie les clients ailleurs, par exemple en
HTTPS.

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

Le plugin décide seul des origines autorisées : il remplace les en-têtes CORS que votre API peut envoyer. La gateway ne refuse pas les autres origines : elle n'envoie pas les en-têtes CORS, et le navigateur bloque la page. Pour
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
- Un client sans consumer est compté par son adresse, et une adresse IPv6 avec tout son /64.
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

### Erreurs et OPTIONS

Vous pouvez aussi épargner à votre API la même erreur, ou la même requête OPTIONS, répétée sans cesse. Chacune a sa propre durée,
et n'est gardée que si vous en donnez une :

```yaml
config:
  ttl: 60
  not_found_ttl: 10
  server_error_ttl: 2
  options_ttl: 600
```

| Option | Réponses gardées |
| --- | --- |
| `not_found_ttl` | Les erreurs 404 et 410 |
| `server_error_ttl` | Les erreurs 500, 502, 503 et 504 de votre API, 5 minutes au plus. Quelques secondes la laissent souffler quand elle est en difficulté |
| `options_ttl` | Les réponses 200 et 204 à une requête OPTIONS, qu'un navigateur envoie avant certains appels à un autre site |

Une erreur n'est jamais gardée plus longtemps, même quand votre API donne la même durée à toutes ses réponses. Les erreurs 401,
403 et 429 ne sont jamais gardées, ni celles de la gateway elle-même.

Un objet créé à une adresse qui répondait 404 est trouvé tout de suite quand son PUT passe par la même gateway et la même route.
Sinon, il est trouvé à la fin de la durée du 404 : gardez `not_found_ttl` court.

Les réponses à OPTIONS sont séparées pour chaque site et selon ce qu'il demande. Avec le plugin [`cors`](#cors), la
gateway y répond déjà sans votre API, et `options_ttl` est inutile.

Ces options demandent la version 0.4.0 du plugin, depuis la [marketplace](../marketplace.md).

### Choisir ce qui est gardé

Sans `rules`, le plugin garde toutes ces réponses. Ici, le compte et le panier ne sont jamais gardés, et les images le sont
pendant une heure :

```yaml
config:
  ttl: 60
  ignore_query_names: ["utm_*", fbclid]
  rules:
    - name: account
      conditions:
        - {field: REQUEST_FILENAME, operator: starts_with, values: [/account, /basket]}
      cache: false
    - name: images
      conditions:
        - {field: REQUEST_FILENAME, operator: wildcard, values: ["/products/*/image"]}
      ttl: 3600
```

La première règle dont toutes les conditions sont vraies décide : leur ordre compte. Une règle sans `conditions` concerne toutes
les requêtes : placez-la en dernier, avec `cache: false`, pour ne garder que ce que les règles précédentes choisissent.

Les conditions s'écrivent comme [celles de `waf`](security.md#combiner-plusieurs-conditions). Une seule des `values` suffit.

| Champ | Ce qu'il contient |
| --- | --- |
| `REQUEST_FILENAME` | Le chemin |
| `ARGS:page` | Un paramètre de l'URL |
| `REQUEST_HEADERS:accept` | Un en-tête |
| `REQUEST_COOKIES:session` | Un cookie |

Les opérateurs sont `equals`, `contains`, `starts_with`, `ends_with` et `wildcard`, où `*` remplace n'importe quel texte. Les
majuscules comptent. Chacun a son contraire, comme `not_equals`, vrai aussi quand le champ est absent.

Une règle ne garde jamais une réponse que votre API interdit de garder. La durée donnée par votre API passe avant le `ttl` d'une
règle, sauf avec `force_ttl`. Quand une règle contourne le cache, `Cache-Status` dit `Soaig; fwd=bypass`.

Avec `ignore_query_names`, `/catalog?utm_source=mail` et `/catalog` partagent une réponse. Votre API reçoit toujours tous les
paramètres : ne citez que ceux qui ne changent jamais sa réponse.

Les règles demandent la version 0.3.0 du plugin, depuis la [marketplace](../marketplace.md) : une version plus ancienne les refuse.

### Qui reçoit une réponse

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

## compression

<!-- plugin: compression -->

Son paquet apporte les bibliothèques de gzip, de Brotli et de Zstandard.

Une réponse en texte devient plus petite, et arrive plus vite sur un réseau lent : de 2 à 15 fois dans [nos mesures](#compression-cpu), selon
son contenu.

```yaml
plugins:
  - name: catalog-compression
    plugin: compression
    service: catalog
    config:
      encodings: [zstd, br, gzip]
      level: balanced
```

<!-- settings: compression -->

Le client dit dans `Accept-Encoding` ce qu'il sait lire. La gateway prend l'encodage qu'il préfère, puis le premier de votre liste.

Une réponse déjà compressée par votre API passe sans changement, comme les erreurs et les réponses avec `Cache-Control: no-transform`.
Les flux d'événements ne sont compressés que si vous ajoutez `text/event-stream` à `types` : chaque événement part toujours aussitôt.

[`response-cache`](#response-cache) garde les réponses telles que votre API les a écrites : chaque client reçoit l'encodage qu'il accepte.

!!! warning "Réponses qui contiennent un secret"
    La taille d'une réponse compressée peut révéler un secret qu'elle contient, quand elle répète aussi un texte de la requête : c'est
    l'attaque BREACH, contre les navigateurs. Les réponses aux requêtes avec un cookie ou avec `Authorization: Basic` ne sont donc pas
    compressées. Activez `with_cookies` seulement si aucune réponse ne contient les deux.

Toutes les gateways doivent être en version 0.12.0 : une plus ancienne refuse une configuration qui utilise ce plugin.

### Taux de compression et processeur { #compression-cpu }

Le gain dépend surtout du contenu : plus une réponse répète les mêmes textes, plus elle se compresse. Voici la part de la taille qui
disparaît au niveau `balanced`, sur de vraies réponses de services publics :

| Réponse | Taille | `zstd` | `br` | `gzip` |
| --- | --- | --- | --- | --- |
| Une version d'un paquet, npm | 3,7 Ko | −49 % | −51 % | −51 % |
| Un dépôt, GitHub | 7,3 Ko | −76 % | −77 % | −77 % |
| Un paquet, PyPI | 10 Ko | −62 % | −64 % | −63 % |
| Une page HTML, l'accueil de soaig.org | 119 Ko | −81 % | −83 % | −81 % |
| Une liste de commits, GitHub | 114 Ko | −83 % | −82 % | −81 % |
| Toutes les versions d'un paquet, npm | 453 Ko | −90 % | −91 % | −88 % |
| Une liste d'issues, GitHub | 131 Ko | −93 % | −94 % | −92 % |

Compresser prend du temps de processeur à la gateway, donc aux autres requêtes. Voici ce que donne chaque niveau sur une réponse JSON de
32 Ko, prise à l'API publique de GitHub, avec une gateway limitée à un cœur :

| Encodage | Niveau | Taille en moins | Réponses par seconde | Processeur en plus par réponse | Mémoire par réponse en cours |
| --- | --- | --- | --- | --- | --- |
| Sans le plugin | | | 49 100 | | |
| `zstd` | `fast` | −86 % | 16 200 | 0,04 ms | 0,3 Mo |
| `zstd` | `balanced` | −87 % | 16 100 | 0,04 ms | 0,5 Mo |
| `zstd` | `small` | −87 % | 7 600 | 0,11 ms | 2,8 Mo |
| `gzip` | `fast` | −85 % | 11 500 | 0,07 ms | 0,3 Mo |
| `gzip` | `balanced` | −86 % | 9 900 | 0,08 ms | 0,3 Mo |
| `gzip` | `small` | −87 % | 8 200 | 0,10 ms | 0,3 Mo |
| `br` | `fast` | −82 % | 11 100 | 0,07 ms | 0,1 Mo |
| `br` | `balanced` | −87 % | 7 500 | 0,11 ms | 0,8 Mo |
| `br` | `small` | −87 % | 5 700 | 0,16 ms | 1,6 Mo |

Le temps grandit avec la réponse. Pour une page HTML de 119 Ko au niveau `balanced`, comptez 0,13 ms avec `zstd`, 0,32 ms avec `gzip` et
0,50 ms avec `br`.

Pour estimer ce qu'il vous faut, multipliez le temps en plus par le nombre de réponses compressées par seconde : 1 000 réponses de 32 Ko par
seconde avec `zstd` au niveau `balanced` prennent 0,04 cœur de plus.

Ces mesures viennent d'un [Mac mini](../performance.md#conditions) avec la version 0.12.0, sauf la mémoire, mesurée sur un serveur Linux. Votre
processeur et vos réponses donneront d'autres chiffres : comparez surtout les lignes entre elles.

Pour en dépenser moins :

- laissez `zstd` en premier dans `encodings` : à taille proche, il prend le moins de temps ;
- gardez le niveau `balanced`. Dans ce tableau, `small` prend de 1,3 à 2,6 fois plus de temps, pour une réponse 3 à 5 % plus petite ;
- rattachez le plugin aux routes dont les réponses sont grandes, et montez `min_bytes` pour laisser passer les petites ;
- laissez-le de côté sur un réseau rapide, entre vos propres services.

Une réponse donnée par `response-cache` est compressée à chaque fois. Une route sans ce plugin ne paie rien.

## redirect

<!-- plugin: redirect -->

À utiliser pour passer les clients en HTTPS, ou vers un nouvel hôte. Le chemin et les paramètres restent les mêmes. Celui-ci couvre tout le
workspace :

```yaml
plugins:
  - name: https-only
    plugin: redirect
    config:
      scheme: https
```

<!-- settings: redirect -->

Donnez au moins `scheme`, `host` ou `port`. Une requête déjà à la bonne adresse continue vers votre API. Le plugin répond avant
l'authentification : le client est redirigé sans que sa clé soit vérifiée.

Une redirection protège la requête suivante, pas la première : une clé envoyée en HTTP a déjà traversé le réseau en clair.

!!! warning "Derrière un répartiteur de charge qui termine HTTPS"
    Réglez d'abord [`SOAIG_TRUSTED_PROXIES`](../operations.md#derriere-un-repartiteur-de-charge). Sans lui, la gateway voit chaque appel en
    HTTP, et `scheme: https` redirige sans fin.

Toutes les gateways doivent être en version 0.10.0 : une plus ancienne refuse une configuration qui utilise ce plugin.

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

À utiliser pour répartir le coût d'une API ou d'un modèle entre des équipes, ou savoir ce qu'un partenaire vous doit.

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

### Donner un prix aux tokens de vos modèles { #token-prices }

Les appels que [`llm-proxy`](ai.md#llm-proxy) envoie à un modèle coûtent ce que coûtent leurs tokens. Donnez les prix de vos
fournisseurs, pour un million de tokens. Ceux-ci sont des exemples : recopiez les vôtres, dans la devise de votre contrat.

```yaml
plugins:
  - name: price-of-ai
    plugin: pricing
    route: llm
    config:
      currency: USD
      token_prices:
        - { provider: openai, model: large-1, input: 2, cached_input: 0.2, output: 10 }
        - { provider: anthropic, model: large-2, input: 3, cached_input: 0.3, cache_write: 3.75, output: 15 }
        - { input: 5, output: 25 }
```

- `provider` est le service qui répond, et `model` le nom que ce fournisseur connaît. Après
  [un secours](../ai-gateway.md#quand-un-fournisseur-est-en-panne), le prix est celui du fournisseur qui a répondu.
- La première ligne qui convient s'applique. Finissez par une ligne sans fournisseur ni modèle : c'est le prix de tout le reste. Un
  modèle auquel aucune ligne ne convient compte pour 0, et les logs de la gateway le nomment une fois.
- Sans `cached_input` ou `cache_write`, ces tokens coûtent autant que l'entrée.
- `price` ajoute un montant à chaque appel. Une réponse de [`llm-cache`](ai.md#llm-cache) ne coûte rien.

Soaig n'est livré avec aucun prix : vérifiez les vôtres quand un fournisseur les change.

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

- Le comptage prend [5 à 6 % du débit](../performance.md#le-cout-de-trois-autres-plugins) de la gateway, pour les appels que couvre un budget.
- Une gateway dépasse le budget du prix d'un appel au plus. Plusieurs gateways se disent ce qu'elles ont dépensé toutes les 10
  secondes, et peuvent le dépasser de ce qu'elles dépensent entre-temps.
- Quand le control plane est arrêté, chaque gateway continue avec le dernier total reçu et ses propres appels.
- Une réponse qui vient d'un cache ou de `mock` ne coûte rien, et passe encore.

### Donner un budget à chaque utilisateur { #consumer-budget }

Donnez à chaque utilisateur un consumer et une clé, puis dites dans `consumer_budget` ce que chacun peut dépenser en un mois :

```yaml
plugins:
  - name: price-of-ai
    plugin: pricing
    route: llm
    config:
      currency: USD
      token_prices: [{ input: 5, output: 25 }]
      consumer_budget: 20
      over_budget: block
  - name: more-for-ann
    plugin: pricing
    route: llm
    consumer: ann
    config:
      currency: USD
      token_prices: [{ input: 5, output: 25 }]
      budget: 100
      over_budget: block
```

Ici, chaque consumer peut dépenser 20 USD, et `ann` 100. Un plugin pour un seul consumer remplace `consumer_budget` quand il a la même
route ou le même service, et un budget. Il remplace aussi les prix : répétez-les. Ajoutez `budget` au premier plugin pour limiter tous
les consumers ensemble.

- Le coût d'un appel n'est connu qu'après la réponse. Le dernier appel d'un utilisateur peut dépasser le budget, et le suivant est refusé.
- Les appels sans consumer partagent un seul budget.
- Seuls les appels que sert `llm-proxy` ont le prix de leurs tokens. Ceux qu'un plugin fait lui-même à un modèle ne comptent pas.
- Mettez vos gateways à jour avant de l'utiliser : une plus ancienne ne compte pas les tokens, et ne limite pas chaque consumer.

Pour limiter un nombre de tokens plutôt qu'un montant, voyez [`token-budget`](ai.md#token-budget). Il refuse toujours les appels au-delà
de sa limite, alors que `pricing` prévient seulement, sauf si vous choisissez `block`. Un utilisateur peut avoir les deux.

### Ce que valent les chiffres

C'est une estimation, pas une facture :

- Une gateway envoie ses comptes toutes les 5 secondes, ou au rythme de son [`SOAIG_REPORT_PERIOD`](../settings.md), et une dernière fois quand elle s'arrête. Une gateway tuée perd les appels
  qu'elle n'avait pas encore envoyés.
- Un nouveau prix s'applique aux appels suivants. Le mois a alors une ligne pour chaque prix.
- Les mois sont en UTC, et rien n'est arrondi.
- Un modèle a un prix pour chaque sorte de tokens. Un fournisseur qui en a d'autres, pour les longs prompts ou les images, facture un
  autre montant.
- Quand un client part au milieu d'une réponse, le fournisseur ne dit pas toujours ce qu'elle a consommé. La gateway compte alors une
  estimation.
- Les coûts restent quand vous supprimez un consumer, une route ou un service. Ils partent avec leur workspace.

Le plugin a besoin du control plane. En mode autonome, seul `block` fonctionne : chaque gateway compte de son côté, depuis son démarrage.
