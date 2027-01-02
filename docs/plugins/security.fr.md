---
title: "Plugins de sécurité : pays, WAF et bannissements"
description: "Protéger vos API avec Soaig : choisir les adresses et les pays, bloquer les attaques avec les règles de l'OWASP, bannir ceux qui insistent."
---

# Plugins de sécurité

Ils arrêtent ce qui ne doit jamais atteindre votre API : une adresse ou un pays indésirable, une attaque, ou quelqu'un qui attaque encore et encore. Pour reconnaître vos
clients, voyez les [plugins d'accès](access.md).

## ip-restriction

<!-- plugin: ip-restriction -->

À utiliser pour n'ouvrir une API qu'à vos bureaux ou aux serveurs d'un partenaire.

```yaml
plugins:
  - name: offices
    plugin: ip-restriction
    service: orders
    config:
      allow: [192.0.2.7, 10.0.0.0/8]
```

<!-- settings: ip-restriction -->

Au moins un des deux est obligatoire. IPv4 et IPv6 sont acceptés. Derrière un répartiteur de charge, réglez d'abord
`SOAIG_TRUSTED_PROXIES`, voir [Exploiter Soaig](../operations.md#derriere-un-repartiteur-de-charge) : sans lui, tous les
clients ont l'adresse du répartiteur.

| Réponse | Raison |
| --- | --- |
| 403 `forbidden` | L'adresse est dans `deny`, ou n'est pas dans `allow` |

## geoip

<!-- plugin: geoip -->

La base vient avec le plugin : les gateways ne téléchargent rien, et personne d'autre n'apprend les adresses
de vos clients.

```yaml
plugins:
  - name: countries
    plugin: geoip
    route: orders
    config:
      allow: [FR, BE, CH]
      never: [198.51.100.0/24]
      header_name: X-Country-Code
```

<!-- settings: geoip -->

Un client refusé reçoit un 403. Sans aucun réglage, le plugin ne refuse personne : il ajoute seulement le champ `country` à ce
qu'envoient `http-log` et `fluent-bit`.
Le [portail](../portal.md#suivre-le-trafic) montre les pays sur une carte.

Les adresses de `never` passent toujours, quel que soit leur pays : un partenaire à l'étranger, ou votre supervision.

`XX` désigne les adresses sans pays connu, comme les adresses privées. Une liste `allow` les refuse : ajoutez-y `XX` si vos
propres services appellent la route depuis un réseau privé.

Derrière un répartiteur de charge, réglez d'abord `SOAIG_TRUSTED_PROXIES`, voir
[Exploiter Soaig](../operations.md#derriere-un-repartiteur-de-charge). Sinon, tous les clients ont l'adresse du répartiteur.

La base, [user-country](https://github.com/sapics/ip-location-db), date du jour où cette version du plugin a été construite. Pour en utiliser
une plus récente, ou celle de MaxMind, DB-IP ou IPinfo, donnez son fichier à la gateway dans `SOAIG_GEOIP_DATABASE`. La
gateway applique un nouveau fichier en moins d'une minute, sans redémarrage. La
[page du plugin](https://github.com/soaig-org/soaig-marketplace/blob/main/plugins/geoip/README.md) donne les commandes.

!!! note "À savoir"
    Le pays d'une adresse est une estimation, et un VPN le change. Ne comptez pas sur lui seul pour protéger quelque chose.

## scheduler

<!-- plugin: scheduler -->

À utiliser pour fermer un back-office la nuit et le week-end, ou une API pendant sa maintenance de chaque semaine.

```yaml
plugins:
  - name: office-hours
    plugin: scheduler
    service: back-office
    config:
      timezone: Europe/Paris
      closed:
        - days: [saturday, sunday]
        - days: [monday, tuesday, wednesday, thursday, friday, saturday, sunday]
          from: "20:00"
          to: "08:00"
```

Ici, le back-office est ouvert du lundi au vendredi, de 08:00 à 20:00. Le dimanche est aussi dans la seconde liste, pour que
le lundi ouvre à 08:00 et non à minuit.

<!-- settings: scheduler -->

Les heures sont celles que l'on lit sur l'horloge du fuseau horaire : 08:00 reste 08:00 en été comme en hiver. Mettez-les
entre guillemets. Une route qui a son propre `scheduler` suit celui-ci, et non celui de son service.

| Réponse | Raison |
| --- | --- |
| 503 `closed` | L'API est fermée. `Retry-After` donne les secondes avant l'ouverture |

- **Ce qui a commencé continue.** Un flux ou une connexion WebSocket reste ouvert jusqu'à sa fin.
- **Les mêmes heures reviennent chaque semaine.** Pour un jour férié, désactivez la route dans le portail.

Le plugin demande Soaig 0.11.0 ou plus récent.

## csp

<!-- plugin: csp -->

À utiliser pour un site web : sa Content Security Policy dit aux navigateurs d'où une page peut charger ses scripts, ses styles et ses
images. Un script qu'un attaquant ajoute à une page ne s'exécute alors pas.

```yaml
plugins:
  - name: shop-policy
    plugin: csp
    route: shop
    config:
      mode: report
      policy:
        default-src: [self]
        img-src: [self, "data:", https://images.example.com]
        object-src: [none]
        base-uri: [self]
        frame-ancestors: [none]
```

<!-- settings: csp -->

1. Commencez par le mode `report`, qui ne bloque rien. Utilisez le site quelques jours, avec ses pages rares.
2. Lisez dans les journaux de la gateway ce que la politique bloquerait :
   `csp: img-src would block https://cdn.example.com on https://shop.example.com/cart`.
3. Ajoutez à la politique les sources que vous connaissez.
4. Passez le mode à `block`. Les rapports continuent.

Les mots n'ont pas de guillemets simples : le plugin les ajoute. Un mot faux, que les navigateurs ignoreraient, est refusé à
l'enregistrement.

Les navigateurs envoient leurs rapports à `/csp-reports`, après le chemin de la route, sans clé. La route doit accepter la méthode
`POST`. La métrique `soaig_csp_reports_total` les compte, et `http-log` les envoie dans le champ `csp`. N'importe qui peut envoyer un
faux rapport : vérifiez une source avant de l'autoriser.

- **Une seule politique à la fois.** Pendant que vous en essayez une nouvelle dans le mode `report`, l'ancienne ne bloque pas.
- **Pas de nonce.** Une politique qui en demande un doit venir du service, qui écrit les pages.
- **La politique du service reste.** Les navigateurs appliquent alors les deux, sauf si vous activez `replace`.

Le plugin demande Soaig 0.10.0 ou une version plus récente.

## waf

<!-- plugin: waf -->

Il reconnaît des attaques comme les injections SQL et les scripts. Les règles sont celles de
l'[OWASP Core Rule Set](https://coreruleset.org), exécutées par [zentinel-modsec](https://crates.io/crates/zentinel-modsec), un
moteur en Rust. Les deux viennent avec le plugin.

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      mode: detect
```

<!-- settings: waf -->

| Réponse | Raison |
| --- | --- |
| 403 `request_blocked` | Le score de la requête a atteint le seuil `threshold` |
| 400 `bad_request` | Le corps n'est pas ce que dit son type, comme un JSON qui ne se termine pas |
| 413 `request_too_large` | Le corps dépasse `max_body_size`, ou contient plus de 1000 valeurs. `on_large_body: pass` l'accepte |
| 503 `waf_unavailable` | Le moteur n'a pas répondu à temps. `on_failure: pass` laisse passer la requête |

Avec `detect`, la gateway ne refuse rien.

### L'activer sans rien casser

Commencez par `detect` et ouvrez la page **Sécurité** du [portail](../portal.md#lire-ce-que-trouve-le-waf). Quand une requête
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

### Ajouter vos propres règles

Les règles de l'OWASP ne changent qu'avec la version du plugin. Ajoutez les vôtres à côté, dans le portail ou en YAML :

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      rules:
        - { name: scanner, field: "REQUEST_HEADERS:user-agent", pattern: "(?i)sqlmap|nikto" }
        - { name: links, field: "ARGS:json.items.*.note", pattern: "https?://", score: 3 }
```

Une règle ajoute son `score` à celui des règles de l'OWASP quand son `pattern`, une
[expression régulière](https://pkg.go.dev/regexp/syntax), se trouve dans le `field` :

| Champ | Ce qu'il contient |
| --- | --- |
| `ARGS` | Tous les paramètres de l'URL et du corps. `ARGS:comment` est l'un d'eux, et ceux d'un corps JSON commencent par `json.` |
| `REQUEST_FILENAME` | Le chemin, décodé : `%20` est une espace |
| `QUERY_STRING` | Ce qui suit le `?`, comme le client l'a écrit |
| `REQUEST_HEADERS`, `REQUEST_COOKIES` | Tous les en-têtes ou cookies, ou un seul avec `:nom` |
| `XML` | Les textes et les attributs d'un corps XML |

Un motif qui prendrait trop de mémoire, comme `\pL{0,100}`, est refusé à l'enregistrement.

### Combiner plusieurs conditions

À la place de `field` et `pattern`, une règle peut avoir jusqu'à 5 `conditions`. Elle s'applique quand toutes sont vraies.
Ici, les pages des administrateurs sont réservées au bureau, et chaque écriture demande un en-tête :

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      rules:
        - name: admin-outside-the-office
          conditions:
            - { field: REQUEST_FILENAME, operator: starts_with, values: [/admin] }
            - { field: CLIENT_IP, operator: in_range, values: [10.0.0.0/8], not: true }
        - name: write-without-token
          conditions:
            - { field: REQUEST_METHOD, operator: equals, values: [POST, PUT, DELETE] }
            - { field: "REQUEST_HEADERS:x-csrf-token", operator: matches, values: ["."], not: true }
```

Une seule des `values` suffit. Avec `not: true`, la condition est vraie quand aucune n'est trouvée, donc aussi quand le champ
est absent. Pour un « ou » entre deux champs, écrivez deux règles.

| Opérateur | Le champ |
| --- | --- |
| `equals`, `contains`, `starts_with`, `ends_with` | Est le texte, le contient, commence ou finit par lui. Les majuscules comptent |
| `matches` | Contient l'expression régulière, une seule. Commencez-la par `(?i)` pour ignorer la casse |
| `in_range` | Est l'une des adresses, comme `192.0.2.7` ou `10.0.0.0/8`. Seulement pour `CLIENT_IP` |

Les conditions lisent les champs ci-dessus, et deux de plus : `REQUEST_METHOD`, la méthode, et `CLIENT_IP`, l'adresse du
client.

Mettez à jour toutes vos gateways avant d'écrire des conditions. Une plus ancienne ne sait pas les lire : elle n'inspecte plus
la route, et `on_failure` dit ce que deviennent les requêtes.

### À quoi s'attendre

- Une inspection [prend du temps](../performance.md#limpact-du-waf), davantage avec un gros corps. Activez le plugin là où il
  est utile, et mesurez.
- Seuls le JSON, le XML et les formulaires sont acceptés au départ. Pour les autres types, comme le PDF, ajoutez l'exception
  `{ rule: 920420 }`.
- Les routes qui ont ce plugin partagent un seul moteur. Ajoutez-leur [`rate-limiting`](traffic.md#rate-limiting), et
  réduisez `max_body_size` au nécessaire : beaucoup de gros corps à la fois peuvent occuper tout le moteur.
- Si vous augmentez `max_body_size`, augmentez aussi `timeout`.
- La gateway garde les règles compilées de 32 listes d'`exceptions` différentes. Au-delà, les inspections deviennent lentes :
  donnez la même liste à plusieurs routes.
- Une règle de l'OWASP nomme le premier champ où elle s'applique. Après une exception pour ce champ, elle peut en nommer un
  autre.
- Les règles lisent moins bien certains endroits : les attributs d'un document XML, le contenu d'un fichier envoyé, et un
  corps JSON annoncé comme un formulaire.
- Les réponses de vos API ne sont pas inspectées. Pour un WebSocket, seule la requête qui ouvre la connexion l'est.
- Les prompts parlent souvent de code et de commandes, qui ressemblent à des attaques. Laissez de côté les routes de vos
  modèles.
- [`http-log`](observability.md#http-log) et [`fluent-bit`](observability.md#fluent-bit) envoient ce qui a été trouvé avec la
  requête. Les métriques `soaig_waf_requests_total` et `soaig_waf_duration_seconds` comptent les requêtes et leur temps
  d'inspection.

## request-validator

<!-- plugin: request-validator -->

[`waf`](#waf) cherche les attaques. Ce plugin ne laisse passer que ce que l'API attend, d'après son document OpenAPI 3.

```yaml
plugins:
  - name: orders-validator
    plugin: request-validator
    service: orders
    config:
      mode: block
      document:
        openapi: 3.1.0
        paths:
          /orders:
            post:
              requestBody:
                required: true
                content:
                  application/json:
                    schema:
                      type: object
                      required: [quantity]
                      additionalProperties: false
                      properties:
                        quantity: { type: integer, minimum: 1 }
```

<!-- settings: request-validator -->

Ici, `POST /orders` avec `{"quantity": 0}` n'atteint jamais le service. Le client reçoit :

```json
{"error": {"code": "invalid_request", "message": "body.quantity must be at least 1."}}
```

### Donner votre document

Le portail prend le document en JSON, et un fichier de configuration peut le contenir en YAML. Avec l'Admin API et
[jq](https://jqlang.org/) :

```bash
jq '{name: "orders-validator", plugin: "request-validator", service: "orders", config: {document: .}}' openapi.json \
  | curl -X POST http://localhost:8001/v1/workspaces/default/plugins -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d @-
```

Les clients appellent les chemins du document après le chemin de son premier serveur : `/v1` pour `https://api.example.com/v1`. Si votre
route ajoute un autre préfixe, donnez-le dans `base_path`. Quand l'API change, donnez le nouveau document.

### Commencer sans refuser

Par défaut, en mode `detect`, tout passe. Les journaux de [`http-log`](observability.md#http-log) et de
[`fluent-bit`](observability.md#fluent-bit) ont un champ `validation` pour chaque requête qui ne respecte pas le document. Il ne contient jamais
une valeur envoyée par le client. Corrigez le document ou les clients, puis choisissez le mode `block`.

| Réponse en mode `block` | Raison |
| --- | --- |
| 404 `unknown_operation` | Le chemin n'est pas dans le document |
| 405 `method_not_allowed` | Le chemin n'a pas cette méthode |
| 400 `invalid_request` | Un paramètre ou le corps JSON ne respecte pas le document, ou demande trop de travail pour être vérifié |
| 415 `unsupported_media_type` | L'opération ne prend pas ce type de corps |
| 413 `request_too_large` | Le corps JSON dépasse `max_body_size` |
| 500 `request_not_checked` | Le plugin ne comprend pas cette partie du document. Le journal d'erreurs de la gateway dit pourquoi |

### Ce qu'il ne vérifie pas

- Les réponses du service, et les identifiants que le document demande : utilisez [`key-auth`](access.md#key-auth),
  [`jwt`](access.md#jwt) ou [`oidc`](access.md#oidc).
- Le contenu d'un formulaire, d'un fichier ou de XML : seul le type du corps est vérifié.
- Les formats comme `email`. Il vérifie `date`, `date-time`, `uuid`, `ipv4`, `ipv6` et `int32`.
- Un document en plusieurs fichiers : réunissez-les d'abord.

Les navigateurs envoient `OPTIONS` avant certains appels : ajoutez [`cors`](traffic.md#cors), qui répond en premier, ou décrivez cette
méthode.

## ban

<!-- plugin: ban -->

Le plugin [`waf`](#waf) refuse les attaques une par une,
celui-ci ferme la porte aux adresses qui insistent.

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

<!-- settings: ban -->

Pour les attaques, les deux plugins doivent s'exécuter sur la route attaquée, avec `waf` en mode `block`. Le bannissement
vaut pour toutes les routes du workspace où `ban` s'exécute, avec un 403 et le code `address_banned`. La page **Sécurité** du portail montre les adresses
bannies, et lève un bannissement.

!!! warning "Avant de l'activer"
    - Derrière un répartiteur de charge, réglez [`SOAIG_TRUSTED_PROXIES`](../operations.md#derriere-un-repartiteur-de-charge). Sans
      lui, tous les clients ont la même adresse.
    - Beaucoup de personnes peuvent partager une adresse, comme celles d'une entreprise : mettez dans `never` celles que vous ne
      pouvez pas refuser.
    - Une adresse IPv6 est bannie avec tout son /64.
    - Sans [Redis ou Valkey](../operations.md#quotas-partages-entre-gateways), chaque gateway compte et bannit de son côté, et oublie
      ses bannissements quand elle redémarre.

### Bannir les adresses qui dépassent leurs limites

Avec `refusals`, le plugin bannit aussi une adresse qui continue après de nombreuses réponses 429 :

```yaml
plugins:
  - name: speed
    plugin: rate-limiting
    config:
      by: ip
      limits: [{ window: minute, limit: 600 }]
  - name: ban
    plugin: ban
    config:
      refusals: 1000
```

- Seules comptent les limites par adresse : `by: ip`, les requêtes sans consumer, et
  [`connection-limiting`](traffic.md#connection-limiting). Un consumer au-dessus de son quota n'est jamais banni pour cela.
- Il n'y a pas de nombre par défaut. Un programme qui contient une erreur peut répéter ses requêtes : commencez haut.
- AbuseIPDB doit aussi confirmer ce bannissement, si vous l'interrogez, mais une telle adresse n'est jamais signalée.

Voir aussi comment [protéger vos API des attaques DDoS](../ddos.md).

### Interroger AbuseIPDB d'abord

Cette option est éteinte par défaut. [AbuseIPDB](https://www.abuseipdb.com) est une liste publique des adresses qui attaquent.
Créez-y une clé d'API, mettez-la dans un fichier de `SOAIG_SECRETS_DIR/<workspace>`, et donnez le nom du fichier dans `secret`.

Ce qui sort de votre gateway :

- Pour interroger : l'adresse, et rien d'autre.
- Pour signaler, seulement avec `report: true` : l'adresse, le nombre d'attaques et leur période, le type et le numéro des règles de l'OWASP. Jamais un chemin, une
  valeur, un en-tête, un jeton, ni le nom de vos propres règles.
- Le signalement part dès que l'adresse a fait assez d'attaques, même si son score ne confirme pas le bannissement.
  Tout le monde peut le lire.
- Une adresse privée ne part jamais.

Aucune requête n'attend AbuseIPDB. S'il ne répond pas, ou si le quota de votre compte est épuisé, personne n'est banni, et `waf`
refuse toujours les attaques. Les essais ont été faits avec un faux serveur, pas avec le vrai service.

## under-attack

<!-- plugin: under-attack -->

Le temps d'une attaque, les clients qui ont une clé passent comme d'habitude, et les autres sont ralentis. Activez-le depuis la
page **Sécurité** du portail, avec le bouton **Mode sous attaque…**, ou dans la configuration :

```yaml
plugins:
  - name: under-attack
    plugin: under-attack
    config:
      ends_at: "2030-01-31T18:00:00Z"
```

<!-- settings: under-attack -->

Un client est connu quand [`key-auth`](access.md#key-auth) ou [`jwt`](access.md#jwt) l'a accepté. Avec
`consumer_required: false`, un jeton valide suffit, même s'il ne correspond à aucun consumer : si votre fournisseur d'identité
laisse tout le monde s'inscrire, un attaquant peut aussi en obtenir un. Sur une route qui ne demande pas de clé, un client est aussi
connu quand il envoie une clé d'API valide du workspace : donnez des clés à vos clients avant d'en avoir besoin.

| Les autres | Réponse |
| --- | --- |
| Envoient trop de requêtes depuis une adresse | 429 `under_attack` |
| Envoient trop de requêtes, toutes adresses réunies | 503 `under_attack` |
| Envoient une requête, avec `refuse: true` | 503 `under_attack` |

Il s'arrête à `ends_at`, à l'horloge de chaque gateway, même quand le control plane est en panne. Sans `ends_at`, il s'arrête quand
vous le désactivez. Chaque gateway compte seule.

Derrière un répartiteur de charge, réglez d'abord
[`SOAIG_TRUSTED_PROXIES`](../operations.md#derriere-un-repartiteur-de-charge). Sans lui, tous les clients ont la même adresse.

## siem

<!-- plugin: siem -->

Les attaques et les accès refusés arrivent dans le produit que votre équipe de sécurité surveille.

```yaml
plugins:
  - name: siem
    plugin: siem
    config:
      url: https://splunk.example.com:8088/services/collector/event
      format: splunk
      secret: splunk
```

<!-- settings: siem -->

Les corps, les paramètres d'URL et les clés ne sont jamais envoyés. Le guide [Événements de sécurité pour un SOC](../siem.md) dit ce que
contient chaque événement, et comment le control plane envoie les connexions et les changements.
