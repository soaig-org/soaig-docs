---
title: "Plugins : JWT, quotas, CORS, OpenTelemetry"
description: "Les plugins officiels de Soaig et leurs réglages, comment ils s'appliquent à une requête et comment écrire les vôtres en Lua."
---

# Plugins

Authentification, quotas, métriques : chaque règle de Soaig est un plugin. Vous activez ceux dont vous avez
besoin, et les autres ne s'exécutent pas : c'est ainsi que Soaig [reste léger](architecture.md#leger-par-choix).

<!-- diagram: request -->

Vingt-cinq sont livrés avec la version 0.5.0. Pour les relier à Prometheus, à Grafana ou à votre fournisseur d'identité,
voyez les [intégrations](integrations.md).

<!-- diagram: plugins -->

## Accès

### key-auth

Identifie le consumer depuis une clé d'API.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `header_names` | `[X-API-Key]` | En-têtes qui peuvent porter la clé, dans l'ordre |
| `query_names` | `[]` | Paramètres d'URL qui peuvent porter la clé. Désactivé par défaut, car les URL finissent dans les journaux |
| `hide_credentials` | `true` | Retire la clé avant d'appeler votre API |

`soaigctl key` génère une clé et son hash. Seul le hash va dans la configuration.

#### Choisir l'en-tête de la clé

Les clients envoient leur clé dans `X-API-Key`, sauf si vous donnez d'autres noms :

```yaml
plugins:
  - name: clients
    plugin: key-auth
    service: orders
    config:
      header_names: [X-Client-Key, Authorization]
```

- Votre liste remplace celle par défaut : ajoutez-y `X-API-Key` si des clients l'utilisent encore.
- La gateway lit le premier en-tête de la liste qui est présent. Si sa clé est fausse, elle n'essaie pas le suivant.
- Avec `Authorization`, `Bearer <clé>` et la clé seule sont acceptés.
- Le plugin s'applique à un service, à une route ou à tout le workspace : chaque API peut donc avoir son en-tête.
- Si vous utilisez [`fluent-bit`](#fluent-bit), ajoutez votre en-tête à son réglage `hide`.

### jwt

Identifie le consumer depuis un jeton signé (JWT), vérifié avec les clés publiques de son émetteur.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `issuer` | obligatoire | Émetteur attendu, le champ `iss` |
| `jwks_uri` ou `public_key` | obligatoire | Adresse des clés publiques de l'émetteur, ou une clé au format PEM |
| `algorithms` | `RS256`, `ES256` | Signatures acceptées, aussi `RS384`, `RS512`, `PS256`, `ES384` et `EdDSA` |
| `audiences` |  | Audiences acceptées, le champ `aud`. À remplir quand l'émetteur sert plusieurs API |
| `resource` |  | Adresse publique à laquelle les personnes se connectent. Les applications IA trouvent alors l'émetteur et [connectent les personnes](connect-ai-apps.md). Sans `audiences`, le champ `aud` doit la contenir |
| `scopes` |  | Scopes que ces applications demandent à l'émetteur. Ils ne sont pas vérifiés |
| `consumer_claim` | `sub` | Champ comparé au `custom_id` des consumers |
| `consumer_required` | `true` | Refuse les jetons valides qui ne correspondent à aucun consumer |
| `leeway` | `10` | Secondes de décalage d'horloge acceptées |
| `hide_credentials` | `false` | Retire le jeton avant d'appeler votre API |

Les jetons signés avec un secret partagé ne sont pas pris en charge.

### acl

Autorise ou refuse les consumers selon leurs groupes. Au moins un réglage est obligatoire.

| Réglage | Sens |
| --- | --- |
| `allow` | Seuls les consumers d'un de ces groupes passent |
| `deny` | Les consumers d'un de ces groupes sont refusés, même si `allow` les laisse entrer |

### ip-restriction

Autorise ou refuse des adresses, comme `192.0.2.7` ou `10.0.0.0/8`. Au moins un réglage est obligatoire.

| Réglage | Sens |
| --- | --- |
| `allow` | Seules ces adresses passent |
| `deny` | Ces adresses sont refusées, même si `allow` les laisse entrer |

Derrière un répartiteur de charge, réglez d'abord `SOAIG_TRUSTED_PROXIES`, voir
[Exploiter Soaig](operations.md#derriere-un-repartiteur-de-charge).

### geoip

Trouve le pays de chaque client à partir de son adresse. Il autorise ou refuse des pays, et indique le pays à votre API et à
vos journaux. La base est dans l'image de la gateway : il n'y a rien à télécharger, et personne d'autre n'apprend les adresses
de vos clients.

| Réglage | Sens |
| --- | --- |
| `allow` | Seuls ces pays passent, comme `FR` ou `GB` |
| `deny` | Ces pays sont refusés, même si `allow` les laisse entrer |
| `header` | En-tête qui indique le pays à votre API. Il remplace celui que le client a envoyé |

```yaml
plugins:
  - name: countries
    plugin: geoip
    route: orders
    config:
      allow: [FR, BE, CH]
      header: X-Country-Code
```

Un client refusé reçoit un 403. Sans aucun réglage, le plugin ne refuse personne : il ajoute seulement le champ `country` à ce
qu'envoient `http-log` et `fluent-bit`.
Le [portail](portal.md#suivre-le-trafic) montre les pays sur une carte.

`XX` désigne les adresses sans pays connu, comme les adresses privées. Une liste `allow` les refuse : ajoutez-y `XX` si vos
propres services appellent la route depuis un réseau privé.

Derrière un répartiteur de charge, réglez d'abord `SOAIG_TRUSTED_PROXIES`, voir
[Exploiter Soaig](operations.md#derriere-un-repartiteur-de-charge). Sinon, tous les clients ont l'adresse du répartiteur.

La base, [user-country](https://github.com/sapics/ip-location-db), date du jour où l'image a été construite. Pour en utiliser
une plus récente, ou celle de MaxMind, DB-IP ou IPinfo, donnez son fichier à la gateway dans `SOAIG_GEOIP_DATABASE`. La
gateway applique un nouveau fichier en moins d'une minute, sans redémarrage. La
[page du plugin](https://github.com/soaig-org/soaig-core/blob/main/plugins/geoip/README.md) donne les commandes.

!!! note "À savoir"
    Le pays d'une adresse est une estimation, et un VPN le change. Ne comptez pas sur lui seul pour protéger quelque chose.

### waf

Détecte les attaques dans les requêtes, comme les injections SQL et les scripts, puis les bloque. Les règles sont celles de
l'[OWASP Core Rule Set](https://coreruleset.org), exécutées par
[zentinel-modsec](https://crates.io/crates/zentinel-modsec), un moteur en Rust, dans l'image de la gateway. Il n'y a rien d'autre
à installer.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `mode` | `detect` | `detect` écrit les attaques dans les journaux et les laisse passer, `block` les refuse |
| `paranoia_level` | `1` | De 1 à 4. Un niveau plus haut trouve plus d'attaques, mais aussi plus de requêtes sans danger |
| `threshold` | `5` | Score à partir duquel une requête est une attaque. Une règle grave ajoute 5 points |
| `exceptions` | `[]` | Règles à ignorer, partout ou dans un seul champ (`field`) |
| `rules` | `[]` | Vos propres règles : un nom (`name`), un champ (`field`), un motif à y trouver (`pattern`) et un `score`, 5 par défaut |
| `max_body_size` | `131072` | Plus gros corps à inspecter, en octets |
| `on_large_body` | `refuse` | Avec `block`, un corps plus gros reçoit un 413. `pass` l'accepte sans l'inspecter |
| `on_failure` | `refuse` | Avec `block`, une requête reçoit un 503 quand le moteur ne répond pas. `pass` l'accepte |
| `timeout` | `2000` | Millisecondes d'attente du moteur |

Commencez par `detect` et ouvrez la page **Sécurité** du [portail](portal.md#lire-ce-que-trouve-le-waf). Quand une requête
sans danger est prise pour une attaque, ignorez la règle depuis cette page, puis passez à `block`. Les journaux de la gateway
donnent aussi le numéro de la règle et le champ, pour écrire l'exception vous-même :

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      mode: block
      exceptions:
        - { rule: 942100, field: "ARGS:json.items.*.note" }
```

Les règles de l'OWASP ne changent qu'avec l'image de la gateway. Ajoutez les vôtres à côté, dans le portail ou en YAML :

```yaml
    config:
      rules:
        - { name: scanner, field: "REQUEST_HEADERS:user-agent", pattern: "(?i)sqlmap|nikto" }
        - { name: links, field: "ARGS:json.items.*.note", pattern: "https?://", score: 3 }
```

Une règle ajoute son `score` à celui des règles de l'OWASP quand son `pattern`, une
[expression régulière](https://pkg.go.dev/regexp/syntax), se trouve dans le `field`. `ARGS` contient tous les paramètres de
l'URL et du corps, `REQUEST_FILENAME` le chemin. La
[page du plugin](https://github.com/soaig-org/soaig-core/blob/main/plugins/waf/README.md) donne les autres. Un motif qui
prendrait trop de mémoire, comme `\pL{0,100}`, est refusé à l'enregistrement.

Une attaque reçoit un 403 avec le code `request_blocked`. `http-log` et `fluent-bit` envoient ce qui a été trouvé avec la
requête. Les métriques `soaig_waf_requests_total` et `soaig_waf_duration_seconds` comptent les requêtes et leur temps
d'inspection.

!!! note "À quoi s'attendre"
    - Une inspection [prend du temps](performance.md#limpact-du-waf), davantage avec un gros corps. Activez le plugin là où il est utile, et mesurez.
    - Seuls le JSON, le XML et les formulaires sont acceptés au départ. Pour les autres types, comme le PDF, ajoutez
      l'exception `{ rule: 920420 }`.
    - Les routes qui ont ce plugin partagent un seul moteur. Ajoutez-leur `rate-limiting`, et réduisez `max_body_size` au
      nécessaire : beaucoup de gros corps à la fois peuvent occuper tout le moteur.
    - Si vous augmentez `max_body_size`, augmentez aussi `timeout`. Quand une inspection dépasse `timeout`, `on_failure`
      s'applique : avec `block`, la requête reçoit un 503.
    - La gateway garde les règles compilées de 32 listes d'`exceptions` différentes. Au-delà, les inspections deviennent lentes :
      donnez la même liste à plusieurs routes.
    - Une règle de l'OWASP nomme le premier champ où elle s'applique. Après une exception pour ce champ, elle peut en nommer un
      autre.
    - Les règles lisent moins bien certains endroits : les attributs d'un document XML, le contenu d'un fichier envoyé, et un
      corps JSON annoncé comme un formulaire.
    - Les réponses de vos API ne sont pas inspectées.
    - Pour un WebSocket, seule la requête qui ouvre la connexion est inspectée, pas les messages.
    - Les prompts parlent souvent de code et de commandes, qui ressemblent à des attaques. Laissez de côté les routes de
      vos modèles.

### ban

Refuse pour un temps les adresses qui attaquent encore et encore. Le plugin [`waf`](#waf) refuse les attaques une par une,
celui-ci ferme la porte aux adresses qui insistent.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `attacks` | `10` | Nombre d'attaques refusées par `waf` à partir duquel une adresse est bannie |
| `period` | `600` | Secondes pendant lesquelles elles sont comptées |
| `duration` | `3600` | Secondes du premier bannissement. Les suivants durent deux fois plus longtemps à chaque fois |
| `max_duration` | `86400` | Plus long bannissement, en secondes |
| `never` | `[]` | Adresses jamais bannies : vos bureaux, vos partenaires, votre supervision |
| `private_addresses` | `false` | Bannit aussi les adresses privées, comme `10.0.0.7` |
| `abuseipdb` | | Interroge [AbuseIPDB](#interroger-abuseipdb-dabord) avant de bannir. Éteint sans ce réglage |

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config: { mode: block }
  - name: ban
    plugin: ban
    config:
      attacks: 10
      period: 600
      duration: 3600
      never: [198.51.100.0/24]
      abuseipdb: { secret: abuseipdb }
```

Les deux plugins doivent s'exécuter sur la route attaquée, avec `waf` en mode `block`. Le bannissement vaut pour toutes les routes
du workspace où `ban` s'exécute, avec un 403 et le code `address_banned`. La page **Sécurité** du portail montre les adresses
bannies, et lève un bannissement.

!!! warning "Avant de l'activer"
    - Derrière un répartiteur de charge, réglez [`SOAIG_TRUSTED_PROXIES`](operations.md#derriere-un-repartiteur-de-charge). Sans
      lui, tous les clients ont la même adresse.
    - Beaucoup de personnes peuvent partager une adresse, comme celles d'une entreprise : mettez dans `never` celles que vous ne
      pouvez pas refuser.
    - Une adresse IPv6 est bannie avec tout son /64.
    - Sans [Redis ou Valkey](operations.md#quotas-partages-entre-gateways), chaque gateway compte et bannit de son côté, et oublie
      ses bannissements quand elle redémarre.

#### Interroger AbuseIPDB d'abord

Cette option est éteinte par défaut. [AbuseIPDB](https://www.abuseipdb.com) est une liste publique des adresses qui attaquent.
Créez-y une clé d'API, mettez-la dans un fichier de `SOAIG_SECRETS_DIR/<workspace>`, et donnez le nom du fichier dans `secret`.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `secret` | obligatoire | Nom du fichier qui contient votre clé d'API |
| `score` | `80` | L'adresse est bannie quand son score sur AbuseIPDB, de 0 à 100, atteint celui-ci. `0` bannit sans interroger |
| `report` | `true` | Signale l'adresse à AbuseIPDB, où tout le monde peut la lire |

Ce qui sort de votre gateway :

- Pour interroger : l'adresse, et rien d'autre.
- Pour signaler : l'adresse, le nombre d'attaques et leur période, le type et le numéro des règles de l'OWASP. Jamais un chemin, une
  valeur, un en-tête, un jeton, ni le nom de vos propres règles.
- Le signalement part dès que l'adresse a fait assez d'attaques, même si son score ne confirme pas le bannissement. Réglez
  `report: false` pour n'en envoyer aucun.
- Une adresse privée ne part jamais.

Aucune requête n'attend AbuseIPDB. S'il ne répond pas, ou si le quota de votre compte est épuisé, personne n'est banni, et `waf`
refuse toujours les attaques. Les essais ont été faits avec un faux serveur, pas avec le vrai service.

### upstream-auth

Appelle un service avec un compte qui reste dans la gateway : un token d'API, un nom et un mot de passe, ou une application
OAuth 2.0. Vos clients gardent leur clé Soaig pour utiliser un SaaS, et ne voient jamais son compte.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `secret` | obligatoire | Nom du fichier qui contient le token, le mot de passe ou le secret client, dans `SOAIG_SECRETS_DIR/<workspace>` |
| `header` | `Authorization` | En-tête qui porte les identifiants |
| `scheme` | `Bearer` dans `Authorization` | Mot placé avant le token, comme `Token`. `none` pour le token seul |
| `query` | | Paramètre d'URL qui porte le token, à la place de l'en-tête |
| `username` | | Nom du compte, pour un service qui demande un nom et un mot de passe |
| `oauth2` | | `token_url`, `client_id`, `client_authentication`, `scopes` et `parameters`, pour obtenir un jeton avec `client_credentials` |
| `hide_client` | `true` | Ne donne au service ni l'adresse du client ni le nom du consumer |

```yaml
plugins:
  - name: crm-account
    plugin: upstream-auth
    service: crm
    config:
      secret: crm
      oauth2:
        token_url: https://login.crm.example.com/oauth/token
        client_id: soaig
        scopes: [contacts.read]
```

La gateway renouvelle le jeton OAuth avant son expiration. Ajoutez [`key-auth`](#key-auth) ou [`jwt`](#jwt) sur le même
service : sans lui, toute personne qui atteint la route utilise votre compte. Rattachez le plugin à un consumer pour lui
donner un autre compte.

Les cookies ne passent dans aucun sens : une session ouverte avec votre compte marcherait sans la gateway. Un compte par
personne, avec son consentement, n'est pas pris en charge.

## Trafic

### rate-limiting

Limite les requêtes sur des fenêtres glissantes.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `limits` | obligatoire | Une à quatre limites, chacune avec une `window` (`second`, `minute`, `hour`, `day`) et une `limit`. Toutes s'appliquent |
| `by` | `consumer` | Ce qui est compté : `consumer`, `ip`, `header` ou `route` |
| `header_name` | | En-tête qui sert à compter, quand `by` vaut `header` |
| `shared` | `false` | Compte ensemble les requêtes de toutes les gateways, voir [Exploiter Soaig](operations.md#quotas-partages-entre-gateways) |
| `hide_headers` | `false` | N'envoie pas les en-têtes RateLimit |

Les requêtes sans consumer ou sans l'en-tête sont comptées par adresse IP.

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

### response-cache

Garde en mémoire les réponses d'un service et les redonne pendant un moment. Votre API travaille moins, et vos clients
attendent moins.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `ttl` | obligatoire | Secondes pendant lesquelles garder une réponse quand votre API n'indique pas de durée, un jour au plus. Avec `0`, seul ce que votre API permet de garder l'est |
| `per_client` | `true` | Sépare les réponses de chaque client |
| `vary_headers` | | Autres en-têtes de la requête qui changent la réponse, comme `X-Tenant` |
| `max_bytes` | `1048576` | Taille maximale d'une réponse à garder, en octets |
| `generation` | `1` | Augmentez ce nombre pour tout oublier, sur toutes les gateways |

```yaml
plugins:
  - name: catalog-cache
    plugin: response-cache
    service: catalog
    config:
      ttl: 60
```

Les réponses 200, 301 et 308 à un GET sont gardées. Votre API a le dernier mot : `Cache-Control`, `Expires` et `Vary` sont
respectés, et une réponse avec un cookie n'est jamais gardée. L'en-tête de réponse `Cache-Status` dit ce qui s'est passé :
`Soaig; hit` quand la réponse vient du cache.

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

### request-size-limiting

Refuse les requêtes dont le corps est trop gros.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `max_bytes` | obligatoire | Taille maximale du corps, en octets |

La [limite du service](operations.md#taille-maximale-des-requetes) s'applique dans tous les cas : ce plugin ne peut que
descendre en dessous.

### cors

Permet aux navigateurs d'appeler une API depuis une autre origine.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `origins` | obligatoire | Origines autorisées, comme `https://app.example.com`, ou `*` pour toutes |
| `methods` | `GET`, `HEAD`, `PUT`, `PATCH`, `POST`, `DELETE` | Méthodes autorisées |
| `headers` | ceux que demande le navigateur | En-têtes de requête autorisés |
| `exposed_headers` | | En-têtes de réponse que les scripts peuvent lire |
| `credentials` | `false` | Autorise les cookies et l'autorisation. Refusé avec l'origine `*` |
| `max_age` | `600` | Secondes pendant lesquelles un navigateur garde la réponse préliminaire |

### pricing

Donne un prix à chaque appel, pour savoir ce que coûte chaque mois par consumer, service, route et workspace.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `price` | obligatoire | Prix d'un appel, comme `0.002`. Avec `0`, les appels sont comptés et ne coûtent rien |
| `currency` | `EUR` | Code de la devise, en trois lettres majuscules. Les devises ne sont jamais converties : chacune a son total |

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

Ici, `acme` paie 0,010 par appel, et les autres 0,012.

Un appel compte quand votre service l'a reçu et n'a pas échoué : une réponse 4xx compte, une 5xx non. Les appels que la gateway
refuse ne comptent pas, ni ceux auxquels répond un plugin comme `mock` ou un cache. Un appel relancé compte une fois.

Lisez les coûts sur la [page Coûts du portail](portal.md#lire-les-couts), ou demandez à l'[Admin API](admin-api.md#etat-de-la-plateforme) du
JSON ou un fichier CSV :

```bash
curl -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  "http://localhost:8001/v1/costs?month=2026-12&workspace=default&format=csv"
```

C'est une estimation, pas une facture :

- Une gateway envoie ses comptes toutes les 10 secondes, et une dernière fois quand elle s'arrête. Une gateway tuée perd les appels
  qu'elle n'avait pas encore envoyés.
- Un nouveau prix s'applique aux appels suivants. Le mois a alors une ligne pour chaque prix.
- Les mois sont en UTC, et rien n'est arrondi.
- Les coûts restent quand vous supprimez un consumer, une route ou un service. Ils partent avec leur workspace.

Le plugin a besoin du control plane, et n'a aucun effet en mode autonome.

## Transformation

### request-transformer

Change les en-têtes et les paramètres d'URL d'une requête avant qu'elle n'atteigne votre API.

| Réglage | Sens |
| --- | --- |
| `headers.remove` | En-têtes à retirer |
| `headers.set` | En-têtes à ajouter ou à remplacer |
| `query.remove` | Paramètres à retirer |
| `query.set` | Paramètres à ajouter ou à remplacer |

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

Les en-têtes que la gateway écrit elle-même, comme `Host` ou `X-Forwarded-For`, sont refusés.

### response-transformer

Change les en-têtes d'une réponse avant qu'elle n'atteigne le client.

| Réglage | Sens |
| --- | --- |
| `headers.remove` | En-têtes à retirer |
| `headers.set` | En-têtes à ajouter ou à remplacer |

### mock

Renvoie une réponse fixe, sans appeler votre API. Il permet de travailler sur une application avant que l'API existe.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `status` | `200` | Statut de la réponse, de 200 à 599 |
| `headers` |  | En-têtes de la réponse. Un corps est envoyé en `application/json`, sauf si vous réglez `Content-Type` |
| `body` |  | Texte de la réponse |
| `delay` | `0` | Millisecondes à attendre avant de répondre, 60000 au plus, pour imiter une API lente |

```yaml
plugins:
  - name: orders-mock
    plugin: mock
    route: orders
    config:
      body: '{"id": 42, "status": "shipped"}'
      delay: 200
```

Il passe en dernier : l'authentification, les quotas et CORS s'appliquent toujours. Chaque route donne une seule réponse.

## IA

Les trois premiers vont ensemble, devant un modèle. La page
[AI Gateway](ai-gateway.md#llm-gateway) montre un exemple complet.

### llm-proxy

Appelle un fournisseur de LLM avec une clé qui reste dans la gateway, et compte les tokens.

Avec `paths`, le plugin n'a besoin ni de service ni de route, et prend un seul réglage, `providers` : la
[liste des fournisseurs](ai-gateway.md#ce-que-soaig-cree-pour-vous), dans l'ordre où les essayer. Sur un service, il prend ceux-ci :

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `format` | obligatoire | `anthropic` pour l'API Messages, `openai` pour OpenAI et tous les services compatibles |
| `secret` | | Nom du fichier qui contient la clé, dans `SOAIG_SECRETS_DIR/<workspace>` |
| `models` | tous | Modèles que les clients peuvent appeler |
| `aliases` | | Noms que les clients peuvent utiliser à la place d'un modèle, comme `fast` |
| `stream_usage` | `true` | Demande la consommation des flux. À désactiver seulement pour un service qui refuse `stream_options` |
| `fallbacks` | | [Autres fournisseurs](ai-gateway.md#quand-un-fournisseur-est-en-panne) à essayer quand celui-ci est en panne : 4 au plus |

Seuls passent les appels dont les tokens peuvent être comptés. La clé ouvrirait aussi les fichiers et les lots de
votre compte : ceux-là reçoivent un 404. Un champ écrit deux fois, ou `Model` à la place de `model`, reçoit un 400.

### token-budget

Donne à chaque consumer un montant de tokens. Demande `llm-proxy`.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `budgets` | obligatoire | Un à trois budgets, chacun avec une fenêtre `window` (`day` ou `month`, en UTC) et un nombre de `tokens`. Tous s'appliquent |
| `weights` | `1` pour chacun | Ce que compte un token : `input`, `cached_input`, `cache_write` et `output` |
| `expected_output` | `1000` | Tokens de sortie réservés pour un appel pendant qu'il s'exécute |
| `alert_at` | | Part du budget qui écrit un avertissement dans les journaux, comme `0.8` |
| `shared` | `false` | Compte ensemble les tokens de toutes les gateways, voir [Exploiter Soaig](operations.md#quotas-partages-entre-gateways) |

Rattachez-le à un consumer pour donner à celui-ci un autre montant :

```yaml
plugins:
  - name: budget-of-ann
    plugin: token-budget
    service: openai
    consumer: ann
    config:
      budgets:
        - { window: month, tokens: 20000000 }
```

Sans `shared`, une gateway qui redémarre compte à nouveau depuis zéro.

### llm-cache

Redonne la réponse d'un modèle à une requête exactement identique. Le fournisseur n'est pas appelé, et la réponse ne coûte aucun
token. Demande `llm-proxy`.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `ttl` | obligatoire | Secondes pendant lesquelles garder une réponse, une semaine au plus |
| `per_client` | `true` | Sépare les réponses de chaque consumer, ou de chaque adresse IP sans consumer |
| `shared` | `false` | Partage les réponses entre les gateways, par [leur Redis](operations.md#quotas-partages-entre-gateways) |
| `max_bytes` | `1048576` | Taille maximale d'une réponse à garder, en octets |
| `generation` | `1` | Augmentez ce nombre pour tout oublier, sur toutes les gateways |

```yaml
plugins:
  - name: openai-cache
    plugin: llm-cache
    service: openai
    config:
      ttl: 3600
```

Il aide quand la même requête revient : tests d'un agent, embeddings de documents qui n'ont pas changé. Il n'aide pas une
conversation, où chaque message fait une nouvelle requête. Une espace de plus fait aussi une nouvelle requête : Soaig ne compare
jamais le sens de deux prompts, donc un client ne reçoit jamais la réponse à une autre question.

Les flux sont gardés aussi, et reviennent en flux. Une réponse coupée n'est jamais gardée, ni un appel où le fournisseur lance
ses propres outils, comme une recherche sur le web. Un client qui veut une nouvelle réponse envoie l'en-tête
`Cache-Control: no-cache`.

Avec `shared`, les réponses sont en clair dans Redis : protégez-le par un mot de passe et TLS. Si Redis s'arrête, les appels
continuent vers le fournisseur.

### agent-guard

Arrête un agent IA qui tourne en rond, ou dont la session dure trop longtemps. Demande `llm-proxy`.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `max_repeats` | `10` | Même outil appelé avec les mêmes arguments ce nombre de fois de suite. `0` désactive ce contrôle |
| `session_header` | `X-Session-ID` | En-tête où l'agent nomme sa session |
| `max_calls`, `max_tokens` | | Appels et tokens qu'une session peut utiliser |
| `session_ttl` | `86400` | Secondes après lesquelles les limites d'une session repartent de zéro |
| `shared` | `false` | Compte ensemble les sessions de toutes les gateways |

Un client peut ne pas donner sa session. Pour limiter un client, utilisez `token-budget`.

### mcp

Offre les opérations d'une API comme outils aux agents IA. Le portail et `soaigctl tools` écrivent ses réglages depuis un
document OpenAPI, voir [AI Gateway](ai-gateway.md#exposer-une-api-en-un-clic).

| Réglage | Défaut | Rôle |
| --- | --- | --- |
| `path` | `/mcp` | Là où les agents se connectent, après le chemin de la route |
| `base_path` | `/` | Chemin du service, placé avant le chemin de chaque outil |
| `instructions` | | Conseils aux agents sur l'usage des outils |
| `allowed_origins` | | Sites web dont les pages peuvent se connecter. Les agents hors d'un navigateur ne sont pas concernés |
| `max_response_size` | `1048576` | Plus grande réponse qu'un outil renvoie, en octets |
| `tools` | requis | Les outils, 500 au plus |

Chaque outil a un `name`, une `description`, une `method` (`GET` par défaut) et un `path` avec ses arguments entre
accolades. `input_schema` décrit ses arguments. `query` et `headers` disent quels arguments y vont, et `body` lequel est
le corps JSON. `enabled: false` cache un outil aux agents. `view: data` montre sa réponse
[en tableau ou en fiche](ai-gateway.md#un-tableau-a-la-place-du-json) dans les applications compatibles avec MCP Apps.

Il se rattache à un service ou à une route. [Prometheus](#prometheus) compte les appels de chaque outil.

## Observabilité

### correlation-id

Ajoute un identifiant pour suivre une requête d'un service à l'autre.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `header_name` | `X-Request-ID` | En-tête qui porte l'identifiant |
| `accept_client_id` | `true` | Garde l'identifiant du client quand il est bien formé |
| `echo` | `true` | Renvoie l'identifiant au client |

### prometheus

Expose les métriques des requêtes à Prometheus, sur `/metrics` au port d'état de la gateway.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `per_consumer` | `false` | Ajoute une étiquette par consumer. À éviter avec des milliers de consumers : chacun crée de nouvelles séries |

### opentelemetry

Envoie une trace des requêtes à un collecteur OpenTelemetry, en OTLP/HTTP.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `endpoint` | obligatoire | Adresse pour les traces, comme `http://collector:4318/v1/traces` |
| `headers` |  | En-têtes à envoyer, comme `Authorization` |
| `service_name` | `soaig` | Nom de la gateway dans les traces |
| `sampling_ratio` | `1` | Part des traces à enregistrer, de 0 à 1. Une trace commencée par le client garde sa propre décision |
| `batch_size`, `flush_interval` | `200`, `1` | Taille maximale d'un lot, et secondes d'attente avant son envoi |

### http-log

Envoie le journal d'accès à une adresse HTTP, par lots, sous forme de tableau JSON.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `url` | obligatoire | Adresse qui reçoit les entrées |
| `headers` |  | En-têtes à envoyer, comme `Authorization` |
| `batch_size`, `flush_interval` | `200`, `1` | Taille maximale d'un lot, et secondes d'attente avant son envoi |

### fluent-bit

Envoie un résumé de chaque requête à l'entrée HTTP de Fluent Bit, avec les en-têtes, les paramètres et les corps que vous
choisissez.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `url` | obligatoire | Adresse de l'entrée HTTP. Son chemin devient le tag |
| `headers` |  | En-têtes à envoyer, comme `Authorization` |
| `include` | tout | Ce qui s'ajoute au résumé : `request_headers`, `query_parameters`, `request_body`, `response_headers`, `response_body`. `[]` n'envoie que le résumé |
| `max_body_bytes` | `65536` | Plus longue partie de chaque corps à envoyer, 262144 au plus. `0` n'envoie aucun corps |
| `hide` |  | En-têtes et paramètres à masquer, en plus des plus courants |
| `batch_size`, `flush_interval` | `200`, `1` | Taille maximale d'un lot, et secondes d'attente avant son envoi |

!!! warning "Les corps partent tels quels"
    Les secrets courants des en-têtes et des paramètres sont masqués, comme `Authorization`, `Cookie` ou `X-API-Key`.
    Les corps ne sont pas modifiés : ils peuvent contenir des mots de passe et des données personnelles. Retirez
    `request_body` et `response_body` de `include` là où cela compte.

## À venir

| Plugin | Prévu pour |
| --- | --- |
| OpenID Connect, mTLS, validation des requêtes, bascule de trafic | v1.0 |
| [Proxy MCP, vos propres MCP Apps](ai-gateway.md) | Prévu |

## Où s'applique un plugin

Un plugin se rattache à tout un workspace, à un service, à une route ou à un consumer. Un consumer peut se
combiner avec un service ou une route. Parmi les plugins officiels,
`waf`, `rate-limiting`, `request-size-limiting`, `pricing`, les deux transformers, `mock`, `upstream-auth`, `llm-proxy`, `token-budget`, `agent-guard`
et les deux caches acceptent un consumer. Les plugins d'IA ne se rattachent jamais à tout un workspace.

Quand plusieurs niveaux ont le même plugin, le plus précis l'emporte : voyez [Ordre des plugins](plugins/order.md).

## Écrire un plugin

Un plugin est un dossier de trois fichiers. Partez de
[soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template).

| Fichier | Rôle |
| --- | --- |
| `handler.lua` | Le code, qui n'utilise que le module `soaig` |
| `schema.json` | Le JSON Schema de ses réglages, vérifié par l'Admin API et la ligne de commande |
| `plugin.yaml` | Nom, version, phases, priorité, rattachements possibles, `protocols` (`http` seul par défaut, ajoutez `grpc` s'il n'a pas besoin du corps), versions de Soaig compatibles |

Placez-le dans `/etc/soaig/plugins/<nom>` et autorisez-le sur la gateway avec
`SOAIG_PLUGINS=bundled,<nom>`.

!!! warning "Un plugin est du code de confiance"
    Les plugins s'exécutent dans le processus de la gateway. Ne chargez que des plugins que vous avez relus
    ou dont vous connaissez l'auteur.
