---
title: "Exploiter la gateway : TLS, santé, quotas"
description: "Exploiter Soaig : contrôles de santé, certificats HTTPS par hôte, quotas partagés entre gateways, répartiteurs de charge et réglages."
---

# Exploiter Soaig

!!! warning "Pas prêt pour la production avant la version 1.0"
    Les versions avant la 1.0 servent à essayer Soaig. Voir la [feuille de route](roadmap.md).

## Contrôles de santé

Un upstream partage le trafic entre plusieurs cibles. Avec un contrôle de santé, une cible en panne ne reçoit
plus de trafic avant son rétablissement.

```yaml
upstreams:
  - name: orders
    targets:
      - { host: orders-1.internal, port: 8080 }
      - { host: orders-2.internal, port: 8080 }
    health_check:
      path: /health

services:
  - name: orders
    host: orders.internal
    upstream: orders
```

Un service l'utilise avec `upstream`. Son `host` reste obligatoire : c'est le nom envoyé à votre API.

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `path` | `/` | Chemin à appeler. Tout statut inférieur à 400 est un succès |
| `interval`, `timeout` | `5`, `2` | Secondes entre deux contrôles, et secondes d'attente d'une réponse |
| `unhealthy_after` | `3` | Échecs de suite avant qu'une cible perde son trafic |
| `healthy_after` | `2` | Succès de suite avant qu'elle en reçoive de nouveau |
| `protocol`, `host` | `http`, la cible | Protocole, et nom pour l'en-tête `Host` et le certificat |

Chaque gateway fait ses propres contrôles. Quand toutes les cibles échouent, elles reçoivent toutes du trafic
de nouveau.

## Sessions collantes et cible la moins occupée

Depuis la version 0.13.0, un upstream sait faire plus que partager ses requêtes à tour de rôle :

```yaml
upstreams:
  - name: shop
    keep_sessions: true
    balancing: least_requests
    targets:
      - { host: shop-1.internal, port: 8080 }
      - { host: shop-2.internal, port: 8080 }
```

| Réglage | Défaut | Sens |
| --- | --- | --- |
| `keep_sessions` | `false` | Les requêtes d'un navigateur vont à la même cible. Pour une application qui garde les sessions de ses utilisateurs en mémoire |
| `balancing` | `in_turn` | `least_requests` choisit la cible qui a le moins de requêtes en cours pour son poids. Pour les flux, WebSocket, ou des requêtes de durées très différentes |

Avec `keep_sessions`, la gateway donne au navigateur un cookie dont le nom commence par `soaig_server_`. Toutes les gateways le comprennent,
même celle qui vient de démarrer : elles ne partagent rien.

- **Pour arrêter un serveur en douceur**, mettez son `weight` à `0`. Il garde ses sessions et n'en reçoit pas de nouvelle. Retirez-le quand ses
  utilisateurs sont partis.
- **Quand un serveur tombe en panne**, un autre prend ses sessions. Ce que le premier gardait en mémoire est perdu : une session dans un
  stockage partagé, comme Redis, est plus sûre quand votre application le permet.
- **Un client sans cookies**, comme la plupart des clients d'API, peut atteindre une autre cible à chaque fois.

Avec `least_requests`, chaque gateway ne compte que ses propres requêtes.

Dans Kubernetes, donnez le nom d'un service headless comme seule cible : la gateway trouve alors chaque pod. Derrière un service habituel, et
avec le [contrôleur Ingress](kubernetes-ingress.md), Kubernetes choisit lui-même le pod et ces réglages ne font rien.

Une gateway peut encore appeler un pod disparu jusqu'à l'expiration de la réponse du DNS, 30 secondes par défaut dans beaucoup de clusters.
Chaque essai attend alors 5 secondes, le `connect_timeout` par défaut, et une requête peut échouer. Pour l'éviter, laissez vos pods servir
un peu plus longtemps avant leur arrêt :

```yaml
spec:
  terminationGracePeriodSeconds: 45 # longer than the pause
  containers:
    - name: shop
      lifecycle:
        preStop:
          exec: { command: [sleep, "35"] }
```

!!! warning "Mettez d'abord toutes les gateways à jour"
    Une gateway plus ancienne que la 0.13.0 ignore ces réglages, et partage les requêtes à tour de rôle.

## HTTPS

| Variable | Ce qu'elle donne |
| --- | --- |
| `SOAIG_TLS_CERTIFICATE`, `SOAIG_TLS_KEY` | Fichiers du certificat par défaut. Ils ouvrent le port 8443 |
| `SOAIG_HTTPS` | `on` ouvre le port 8443 sans certificat par défaut. Un hôte qui n'en a pas en reçoit alors un qu'aucun client n'accepte |
| `SOAIG_CERTIFICATES_DIR` | Dossier des certificats par hôte : `<nom>/tls.crt` et `<nom>/tls.key` |

Remplacez un fichier pour renouveler un certificat : la gateway l'applique en moins de 10 secondes, sans
redémarrage.

Le control plane peut aussi donner ses certificats à chaque workspace : [les vôtres](admin-api.md#votre-certificat), ou ceux qu'il
obtient et renouvelle avec [Let's Encrypt](admin-api.md#lets-encrypt). Pour un même hôte, un fichier de la gateway l'emporte.

### Versions et chiffrements TLS

À partir de la version 0.5.0, la gateway accepte TLS 1.2 et 1.3 de la part des clients, avec les chiffrements de la
[configuration « intermediate »](https://docs.tlsref.org/server-side-tls.html) lancée par Mozilla. TLS 1.0 et 1.1 sont toujours
refusés. Deux variables la rendent plus stricte, ou laissent entrer un ancien client :

| Variable | Défaut | Signification |
| --- | --- | --- |
| `SOAIG_TLS_MIN_VERSION` | `1.2` | Plus ancienne version acceptée : `1.2` ou `1.3` |
| `SOAIG_TLS_CIPHERS` | ceux d'« intermediate » | Seuls chiffrements acceptés, avec leurs noms OpenSSL |

Par exemple, pour n'accepter que l'AES avec 256 bits :

```bash
SOAIG_TLS_CIPHERS=TLS_AES_256_GCM_SHA384,ECDHE-ECDSA-AES256-GCM-SHA384,ECDHE-RSA-AES256-GCM-SHA384
```

Donnez au moins un chiffrement pour chaque version acceptée. Pour TLS 1.2, prenez celui qui convient à votre certificat :
`ECDSA` ou `RSA`. La gateway ne démarre pas avec un chiffrement inconnu ou sans confidentialité persistante, et ses journaux
le nomment. Ces réglages sont lus au démarrage et valent pour tous ses hôtes.

### TLS mutuel (mTLS)

Avec le TLS mutuel, le client présente lui aussi un certificat. Soaig peut en demander un à vos clients, et en présenter un à une API qui
en demande. Mettez d'abord toutes les gateways à jour en 0.11.0 : une plus ancienne garde sa dernière configuration dès que vous l'utilisez.

**Le demander aux clients d'un workspace.** Le workspace doit avoir une [liste d'hôtes](admin-api.md#reserver-des-hotes-a-un-workspace).
Donnez les certificats des autorités qui signent ceux de vos clients, jusqu'à la racine. Dans le portail, c'est dans l'onglet
**Certificats** du workspace. Avec l'Admin API :

```bash
jq -n --rawfile client_authorities clients-ca.crt '$ARGS.named' \
  | curl -X PUT http://localhost:8001/v1/workspaces/shop \
      -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d @-
```

Les gateways refusent maintenant un client sans bon certificat avec un `403`, et un appel en HTTP aussi. `null` arrête ce contrôle. Vos
plugins s'exécutent toujours ensuite, pour connaître le consumer par exemple.

**Laisser Soaig signer les certificats.** À partir de la version 0.12.0, vous n'avez pas besoin de votre propre autorité. Dans l'onglet
**Certificats**, un administrateur crée l'autorité du workspace, puis ses éditeurs créent un certificat pour chaque client. Avec
l'Admin API, en HTTPS ou sur localhost :

```bash
workspace=http://localhost:8001/v1/workspaces/shop
curl -X POST $workspace/client-authority -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d '{}' \
  | jq -r .certificate > clients-ca.crt
curl -X POST $workspace/client-certificates -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"name": "partner", "days": 90}' | jq -r '.certificate + .private_key' > partner.pem
```

Donnez `clients-ca.crt` dans `client_authorities`, comme ci-dessus, une fois que vos clients ont leur certificat : rien ne change pour eux
avant. Vos propres autorités peuvent rester à côté. Le client appelle ensuite avec `curl --cert partner.pem https://...`.

- Soaig montre la clé privée une seule fois et ne la garde pas. Un client qui veut garder sa clé envoie une demande de certificat (CSR),
  dans le champ `request`.
- Un certificat vit 90 jours, ou jusqu'à 365 avec `days`. Soaig ouvre un [problème](portal.md#recevoir-les-problemes-par-e-mail) avant la
  fin. Pour le renouveler, créez-en un autre avec le même nom, puis révoquez l'ancien.
- Pour révoquer un certificat, utilisez le bouton de sa ligne, ou `DELETE` sur `client-certificates/<serial>`. Les gateways le refusent en
  quelques secondes. Mettez d'abord toutes les gateways à jour en 0.12.0.
- Si la clé de l'autorité a pu être connue, ou si `encryption.key` est perdu, remplacez l'autorité : les gateways refusent tous les
  certificats qu'elle a signés.
- Une autorité remplacée ou supprimée ne peut pas revenir dans `client_authorities` : les clients qu'elle a révoqués reviendraient aussi.
- Un autre workspace peut utiliser cette autorité. Les éditeurs du premier workspace peuvent alors ouvrir l'autre à des clients.

**Refuser un client révoqué.** À partir de la version 0.12.0, donnez aussi la liste de révocation (CRL, version 2, en PEM) de votre autorité,
dans le même onglet ou avec l'API d'administration. Les listes de plusieurs autorités vont dans le même fichier, jusqu'à 256 Kio :

```bash
jq -n --rawfile client_revocations clients-ca.crl '$ARGS.named' \
  | curl -X PUT http://localhost:8001/v1/workspaces/shop \
      -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d @-
```

Les gateways refusent aussitôt ces clients avec un `403`, même sur une connexion déjà ouverte. Mettez d'abord toutes les gateways à jour
en 0.12.0. Envoyez la nouvelle liste chaque fois que votre autorité révoque un certificat : Soaig ne la télécharge pas, et garde la
dernière jusqu'à ce que vous la remplaciez.

**Présenter un certificat à un service.** Ajoutez-le au workspace comme [les autres](admin-api.md#votre-certificat), avec
`"purpose": "client"`, puis nommez-le dans le service :

```yaml
services:
  - name: bank
    protocol: https
    host: api.bank.example
    client_certificate: partner
```

Vous pouvez aussi le garder sur la gateway, sans le control plane : mettez le certificat et sa clé, en PEM, dans le fichier
`<workspace>/partner` de [`SOAIG_SECRETS_DIR`](settings.md). Ce fichier gagne. Sans le certificat, l'appel échoue avec un `503`.

Si l'API a un certificat d'une autorité privée, ajoutez cette autorité au service, dans `authorities`. Elle remplace alors les publiques.

!!! note "Ce qu'il ne fait pas"
    - Rien ne marche derrière un répartiteur qui termine le TLS : la gateway ne voit pas le certificat du client.
    - Soaig n'interroge pas l'autorité pour chaque certificat (OCSP), et rien ne vous prévient quand une liste de révocation est en retard.
    - Les listes de révocation concernent vos clients, pas les certificats des services.
    - Un certificat client ne devient pas un consumer.
    - `authorities` ne marche pas avec `grpcs`. `client_certificate` marche.
    - Les [contrôles de santé](#controles-de-sante) en HTTPS ne présentent pas de certificat, et n'acceptent que les autorités publiques.
      Contrôlez plutôt en HTTP.

## Quotas partagés entre gateways

Par défaut, chaque gateway compte de son côté. Pour compter ensemble :

1. Réglez `SOAIG_REDIS_URL` sur chaque gateway, avec l'adresse d'un Redis ou d'un Valkey, comme
   `rediss://user:password@redis:6379/0`. Redis Cluster n'est pas encore pris en charge.
2. Ajoutez `shared: true` au plugin [rate-limiting](plugins/traffic.md#rate-limiting).

Les gateways se synchronisent en arrière-plan : une limite peut donc être dépassée pendant un quart de
seconde. Si Redis s'arrête, le trafic continue et chaque gateway compte seule.

## Derrière un répartiteur de charge

Donnez à `SOAIG_TRUSTED_PROXIES` les adresses de vos répartiteurs, comme `10.0.0.0/8`. La gateway lit alors
l'adresse du client dans `X-Forwarded-For`. Elle ignore cet en-tête s'il vient de quelqu'un d'autre.

Depuis la version 0.5.0, elle lit aussi `X-Forwarded-Proto` quand il vient de ces adresses. Quand le répartiteur termine le HTTPS,
vos API reçoivent alors `https` et le port 443, comme le client les a appelées. Le répartiteur doit remplacer le
`X-Forwarded-Proto` envoyé par un client, et non le compléter.

## Arrêter un service un moment

Depuis la version 0.5.0, mettez `enabled: false` sur un service ou sur une route, ou utilisez son interrupteur dans le
[portail](portal.md#arreter-un-service-ou-une-route). Ses requêtes reçoivent un 503, et aucune autre route ne les prend. Les
réglages restent, et `enabled: true` le relance. Les contrôles de santé continuent : vous voyez si l'API est prête avant de la
relancer.

## Délais et nouvelles tentatives

Un service a ses délais, en millisecondes, et son nombre de nouvelles tentatives. Une route peut remplacer chacun d'eux :

```yaml
services:
  - name: orders
    host: orders.internal
    connect_timeout: 2000
    read_timeout: 10000
    retries: 2

routes:
  - name: orders
    service: orders
    paths: [/orders]
  - name: reports
    service: orders
    paths: [/reports]
    read_timeout: 120000
    retries: 0
```

| Réglage | Défaut d'un service | Sens |
| --- | --- | --- |
| `connect_timeout` | `5000` | Attente maximale pour se connecter |
| `write_timeout` | `60000` | Attente maximale entre deux écritures de la requête |
| `read_timeout` | `60000` | Attente maximale sans aucun octet de la réponse |
| `retries` | `2` | Autres tentatives après un échec, de 0 à 10 |

La gateway réessaie quand elle ne peut pas se connecter, n'a pas de réponse à temps, ou reçoit un 502, 503 ou 504.
Elle utilise une autre cible de l'upstream quand il y en a une. Si toutes les tentatives échouent, le client reçoit le
dernier échec.

Un `POST` ou un `PATCH` déjà envoyé n'est jamais répété : une commande n'est pas passée deux fois.

Les délais s'appliquent à chaque tentative. Avec un `read_timeout` de 10 secondes et 2 nouvelles tentatives, un client
peut attendre 30 secondes.

## Taille maximale des requêtes

Un service refuse un corps de plus de 10 Mo, sauf si vous lui donnez sa propre limite, en octets :

```yaml
services:
  - name: files
    host: files.internal
    max_body_size: 52428800
```

| Variable de la gateway | Défaut | Sens |
| --- | --- | --- |
| `SOAIG_MAX_BODY_SIZE` | `10m` | Limite d'un service sans `max_body_size` |
| `SOAIG_BODY_SIZE_CEILING` | `100m` | Plus grand `max_body_size` que la gateway applique |

Un corps envoyé sans sa longueur est stocké jusqu'à ce plafond avant d'être refusé.

## Services gRPC

Depuis la version 0.4.0, un service peut parler gRPC. Son protocole est `grpc`, ou `grpcs` avec TLS. Une route prend tout
un service gRPC, ou une seule méthode :

```yaml
services:
  - name: orders
    protocol: grpc
    host: orders.internal
    port: 50051

routes:
  - name: orders
    service: orders
    paths: [/shop.v1.Orders]
  - name: cancel
    service: orders
    paths: [/shop.v1.Orders/Cancel]
```

Les clients se connectent aux ports habituels de la gateway, avec ou sans TLS. Mettez toutes les gateways en 0.4.0 avant
d'ajouter le premier service gRPC : une plus ancienne ne connaît pas ce protocole.

- **Plugins.** Les clés, les jetons, les groupes, les quotas, les journaux et les métriques fonctionnent. Un refus est une
  erreur gRPC, comme `UNAUTHENTICATED`. Les plugins qui ont besoin d'un corps ou d'une réponse HTTP ne fonctionnent pas :
  `waf`, `request-size-limiting`, `mock` et les plugins d'IA. Le control plane refuse une configuration qui en place un sur
  une route gRPC.
- **Flux.** Ils fonctionnent dans les deux sens. `read_timeout` termine un flux quand le service n'envoie rien pendant
  60 secondes : augmentez-le pour ceux qui restent silencieux plus longtemps, jusqu'à une heure. Un client qui garde son
  côté ouvert sans rien envoyer pendant une heure est coupé aussi.
- **Tailles.** `max_body_size` ne s'applique pas. Votre serveur gRPC limite chaque message. Un appel qui annonce une
  longueur supérieure à `SOAIG_BODY_SIZE_CEILING` est refusé, mais les clients gRPC en annoncent rarement une.
- **Nouvelles tentatives.** Seule une connexion qui a échoué est retentée. Un appel déjà envoyé n'est jamais répété.
- **Métriques.** Le résultat d'un appel est compté comme le statut HTTP de même sens : `UNAVAILABLE` est un 503.

Dans un upstream, un contrôle de santé avec `protocol: grpc` appelle le service standard `grpc.health.v1.Health` de chaque
cible.

gRPC-Web, pour les navigateurs, n'est pas pris en charge.

## Surveiller la charge

Une gateway partage son travail entre plusieurs workers, et chacun utilise un processeur au maximum. Un worker plein fait
attendre les requêtes, même quand la machine semble tranquille.

La page d'une gateway dans le [portail](portal.md) montre la charge de chaque worker sur la dernière minute. La flotte
signale les gateways saturées. Pour une alerte, Prometheus lit les mêmes chiffres sur `/metrics`, sur le port d'état de la
gateway :

| Métrique | Signification |
| --- | --- |
| `soaig_worker_cpu_ratio` | Part d'un processeur utilisée par le worker |
| `soaig_worker_event_loop_lag_seconds` | Temps pendant lequel une requête attend le worker, en moyenne |
| `soaig_worker_saturated` | 1 après une minute à 90 % d'un processeur, ou à 10 ms d'attente en moyenne, ou quand le worker est bloqué |
| `soaig_node_connections_active`, `soaig_node_connections_limit` | Connexions des clients, et ce que les workers peuvent tenir |

Quand une gateway est saturée, augmentez le nombre de workers avec `SOAIG_WORKERS` si des processeurs sont libres, ou
ajoutez une gateway. Une gateway est aussi saturée quand les clients occupent 40 % des connexions : chaque requête vers
un service en prend une deuxième, et des clients sont refusés avant qu'ils en occupent la moitié.

Si vous limitez le conteneur à une partie d'un processeur, comme 0,8 pour un worker, regardez les chiffres :
l'avertissement peut ne pas venir.

## Mettre à jour

Le [portail](portal.md) annonce une nouvelle version de Soaig, avec un lien vers ses notes de version. Pour cela, le control
plane demande à GitHub la dernière version publiée quand il démarre, puis une fois par jour. La requête ne dit rien de votre
installation, pas même sa version. `SOAIG_UPDATE_CHECK=off` sur le control plane désactive cette vérification. Sans accès à
Internet, Soaig fonctionne de la même façon et n'annonce rien. Une version de développement ou une préversion ne cherche pas
de version plus récente.

1. Sauvegardez la base, par exemple avec `pg_dump` : revenir à une version plus ancienne n'est pas pris en charge une fois
   son schéma modifié.
2. Lancez la nouvelle version du control plane. Il met le schéma à jour tout seul. En cas d'échec, rien ne change et il ne
   démarre pas.
3. Lancez la nouvelle version des gateways. Les autres continuent de servir pendant ce temps. Le
   [portail](portal.md#suivre-le-trafic) montre celles qui restent.
4. N'utilisez les nouveaux plugins et réglages qu'une fois toutes les gateways à jour. Une gateway plus ancienne refuse
   une configuration qui en contient, et garde la précédente.

!!! warning "De la 0.11.0 à la 0.12.0"
    - L'image de la gateway n'a que 14 plugins. Si vous en utilisez un autre, comme `waf`, `oidc` ou `llm-proxy`,
      [installez-le avant la mise à jour](marketplace.md#installer-les-plugins-manquants) : sans lui, une nouvelle gateway n'a pas de
      configuration et répond 503.
    - Une gateway [sans control plane](deployment.md#sans-control-plane) a besoin de ces plugins dans `/etc/soaig/plugins`, et de leurs noms
      dans `SOAIG_PLUGINS`.
    - Les images sont maintenant sur `ghcr.io/soaig-org`. Si vous suivez `latest` sur Docker Hub, vous restez en 0.11.0 tant que vous ne changez
      pas leur nom.
    - Mettez à jour toutes les gateways avant de révoquer un [certificat client](#tls-mutuel-mtls) : une plus ancienne garde sa configuration et
      l'accepte toujours.
    - `cors`, `acl` et `key-auth` ont une nouvelle priorité habituelle : 2010, 955 et 998. Si vous avez donné à un autre plugin une `priority`
      entre leur ancien nombre et le nouveau, vérifiez l'[ordre](plugins/order.md#changer-lordre).
    - Pour revenir à la 0.11.0, restaurez la base que vous avez sauvegardée avant la mise à jour. Ne le faites plus dès que Soaig refuse des
      certificats révoqués : la 0.11.0 les accepterait de nouveau.

!!! warning "De la 0.10.0 à la 0.11.0"
    - Attendez que toutes les gateways soient en 0.11.0 avant d'utiliser le [TLS mutuel](#tls-mutuel-mtls) ou un des nouveaux plugins :
      `request-validator`, `webhook-signature`, `tool-acl` et `secret-mask`. Une gateway plus ancienne refuse une configuration qui en
      contient, et garde la précédente : un workspace qui demande des certificats y reste ouvert à tous les clients.
    - Ne remettez jamais un control plane en 0.10.0, et n'en faites pas tourner un à côté d'un 0.11.0, tant qu'un workspace demande des
      certificats : il ne connaît pas ce réglage, et le workspace accepterait tous les clients.
    - [`cors`](plugins/traffic.md#cors) décide seul des origines : il remplace `Access-Control-Allow-Origin` et
      `Access-Control-Allow-Credentials` de votre service. Si vous comptiez dessus, écrivez vos origines et `credentials` dans le plugin.
    - `rate-limiting` et `token-budget` comptent un client IPv6 sans consumer avec tout son réseau /64, et non plus par son adresse.
    - Si vous construisez votre image à partir de celle de la gateway, elle ne contient plus `luajit`, ni les modules NGINX `image_filter`,
      `xslt_filter` et `geoip` avec leurs bibliothèques. Le plugin `geoip` ne change pas.
    - Si vous avez installé `llm-proxy`, `fluent-bit`, `agent-guard`, `token-budget` ou `upstream-auth` depuis la [marketplace](marketplace.md),
      ils remplacent ceux de l'image, qui sont corrigés. Mettez-les à jour depuis la marketplace, ou désinstallez-les une fois toutes les
      gateways en 0.11.0.
    - Pour revenir à la 0.10.0, restaurez la base que vous avez sauvegardée avant la mise à jour.

!!! warning "De la 0.9.0 à la 0.10.0"
    - Si vous utilisez l'[Ingress Kubernetes](kubernetes-ingress.md), passez directement à la 0.11.0 : avec la 0.10.0, son contrôleur peut
      [ne pas réussir à joindre le control plane](https://github.com/soaig-org/soaig-core/issues/243).
    - Attendez que toutes les gateways soient en 0.10.0 avant d'utiliser [`redirect`](plugins/traffic.md#redirect) : une gateway plus ancienne
      refuse une configuration qui le contient, et garde la précédente.
    - Attendez aussi avant d'utiliser `schemes` sur une route, ou `headers.add` dans `request-transformer` : une gateway plus ancienne les
      ignore. Une route réservée à HTTPS y répond aussi en HTTP.
    - Ne [changez pas la clé de signature](deployment.md#changer-la-cle-de-signature) avant non plus : une gateway plus ancienne refuse ce que la
      nouvelle clé signe.
    - Pour revenir à la 0.9.0, restaurez la base que vous avez sauvegardée avant la mise à jour.

!!! warning "De la 0.8.0 à la 0.9.0"
    - Attendez que toutes les gateways soient en 0.9.0 avant d'utiliser `oidc`, `siem`, `semantic-cache`, ou les nouveaux réglages de
      `http-log` et de `pricing`. Une gateway plus ancienne compte les appels mais pas les tokens, et n'arrête pas un utilisateur qui dépasse
      son propre budget.
    - Avant d'utiliser [votre propre plugin](marketplace.md#essayer-votre-propre-plugin), ajoutez `uploaded` au `SOAIG_PLUGINS` des gateways
      qui le servent. Sans cela, une gateway refuse toute la configuration de ses routes et garde la précédente.
    - Si vous avez installé `pricing`, `token-budget` ou `llm-proxy` depuis la [marketplace](marketplace.md), mettez-les à jour une fois les
      gateways en 0.9.0. Un plugin installé remplace celui de l'image, même quand il est plus ancien.
    - Sauvegardez le dossier du control plane avec sa base : il contient les clés de l'installation. S'il est vide alors que la base a déjà
      servi, le control plane ne démarre pas.
    - Gardez le port 8005 sur votre réseau privé. Quand le control plane a `ca.key`, un client sans certificat peut y ouvrir une connexion. Il
      peut seulement demander à rejoindre Soaig, avec un jeton.
    - Pour revenir à la 0.8.0, restaurez la base que vous avez sauvegardée avant la mise à jour.

!!! warning "De la 0.7.0 à la 0.8.0"
    - Relancez [`soaigctl certs`](deployment.md#avec-des-fichiers-plutot-que-des-jetons) pour le control plane, avec les mêmes options qu'avant, puis copiez
      son dossier et redémarrez-le. Cela ajoute `ca.key`, qui renouvelle les certificats des gateways, et `encryption.key`, qui protège les
      clés privées des workspaces. Gardez une copie de ces deux fichiers, et protégez leur dossier : qui le lit peut créer des gateways.
    - Attendez que toutes les gateways soient en 0.8.0 avant d'écrire une règle du WAF avec [plusieurs
      conditions](plugins/security.md#combiner-plusieurs-conditions) : une plus ancienne ne peut pas inspecter les routes qui l'utilisent.
    - Attendez aussi avant d'utiliser `path_type: exact` ou l'[Ingress Kubernetes](kubernetes-ingress.md) : une gateway plus ancienne lit un
      chemin exact comme un préfixe.
    - Si vous avez installé `response-cache`, `llm-cache` ou `waf` depuis la [marketplace](marketplace.md), mettez-les à jour une fois les
      gateways en 0.8.0. Un plugin installé remplace celui de l'image, même quand il est plus ancien.
    - `SOAIG_PUBLIC_URL` est maintenant vérifiée même sans fournisseur d'identité. Le control plane ne démarre pas avec une adresse en
      `http://`, sauf si elle est locale.
    - Une gateway ne démarre pas avec un `geoip` plus ancien que la 0.3.0 dans `/etc/soaig/plugins` : retirez-le, ou mettez-le à jour avant.
    - Si vous avez écrit un plugin qui appelle `soaig.request.country()`, il ne reçoit un pays que sur les routes qui utilisent `geoip`.
      `soaig.traffic.count_country` n'existe plus.
    - Pour revenir à la 0.7.0, restaurez la base que vous avez sauvegardée avant la mise à jour.

!!! warning "De la 0.6.0 à la 0.7.0"
    - Attendez que toutes les gateways soient en 0.7.0 avant de donner un `budget` à une API.
    - Attendez aussi avant d'installer, depuis la [marketplace](marketplace.md), une version d'un plugin qui demande Soaig 0.7.0, comme
      celles de `waf`, `data-mapper` et `pricing`. Une gateway encore en 0.6.0 la refuse, et refuse toute nouvelle
      configuration tant que vous ne la mettez pas à jour.
    - Dans `llm-proxy`, `fallbacks` est déprécié. Il marche jusqu'à la version 1.0 : [passez à
      `providers`](ai-gateway.md#quand-un-fournisseur-est-en-panne) quand vous le pouvez.
    - Si vous avez écrit un plugin qui appelle `soaig.start_engine`, mettez-le à jour : cette fonction a changé.
    - Avant de revenir à la 0.6.0, remplacez chaque rôle `none` : l'ancien control plane le prend pour un droit de lecture. Restaurez
      ensuite la base que vous avez sauvegardée avant la mise à jour.

!!! warning "De la 0.5.0 à la 0.6.0"
    - Si vous utilisez le plugin `waf`, mettez à jour vos gateways : son moteur prend maintenant une quantité de mémoire bornée,
      quel que soit le nombre de connexions.
    - Attendez que toutes les gateways soient en 0.6.0 avant d'activer le mode [sous attaque](plugins/security.md#under-attack).
    - Le journal d'accès s'écrit par blocs : une ligne arrive jusqu'à une seconde après sa requête.
    - Attendez aussi avant d'[installer un plugin](marketplace.md) : une gateway plus ancienne refuse une configuration qui l'utilise.
    - Si vous réglez `SOAIG_PLUGINS` vous-même, ajoutez `installed` pour accepter les plugins de la marketplace : la valeur par défaut est
      maintenant `bundled,installed`.
    - Un plugin de `/etc/soaig/plugins` qui porte le nom d'un plugin de l'image le remplace maintenant. Avant, la gateway ne démarrait
      pas.
    - Chaque réponse en cours prend environ 14 Ko de plus dans la gateway, qui transmet les grosses plus vite.
    - Une date dans un fichier déclaratif, comme `anthropic-version: 2023-06-01`, reste maintenant le texte que vous avez écrit. Corrigez à
      la main une valeur déjà changée.
    - Pour revenir à la 0.5.0, restaurez la base que vous avez sauvegardée avant la mise à jour.

!!! warning "De la 0.4.0 à la 0.5.0"
    - Attendez que toutes les gateways soient en 0.5.0 avant d'ajouter un nouveau plugin, `fallbacks` ou un
      `llm-proxy` avec `paths`. Attendez aussi avant
      d'arrêter un service ou une route, ou de changer l'ordre des plugins : une gateway plus ancienne ignore ces deux réglages. Elle
      ignore aussi `include` de `fluent-bit`, et envoie tout.
    - La gateway refuse par défaut les anciens chiffrements de TLS 1.2 (CBC, ou sans confidentialité persistante). Si un ancien
      client a besoin d'un chiffrement avec confidentialité persistante, [listez les chiffrements](#versions-et-chiffrements-tls).
    - Derrière un répartiteur de `SOAIG_TRUSTED_PROXIES` qui termine le HTTPS, vos API reçoivent maintenant `https` et le port 443.
    - Le WAF a un nouveau moteur. Ses journaux nomment le premier champ où une règle de l'OWASP s'applique, et pas les suivants. Un
      corps multipart dont les lignes finissent sans retour chariot est maintenant refusé.
    - Une règle à vous sur `REQUEST_BODY` voit maintenant aussi le texte d'un corps JSON ou XML.
    - Une règle à vous dont le motif prendrait trop de mémoire, comme `\pL{0,100}`, est refusée au prochain changement de son
      workspace : raccourcissez-la avant.
    - Une gateway dont le certificat expire perd aussitôt son control plane. Son trafic continue.
    - Mettez à jour tous les control planes ensemble. Un control plane en 0.4.0 refuse tout changement d'un workspace qui réserve
      des hôtes et contient une route sans hôte, ce que la 0.5.0 accepte.
    - Dans votre propre règle Prometheus, comparez les connexions à 40 % de leur limite : un seuil plus haut n'avertit jamais.
    - Pour revenir à la 0.4.0, restaurez la base que vous avez sauvegardée avant la mise à jour.

!!! warning "De la 0.3.0 à la 0.4.0"
    - Attendez que toutes les gateways soient en 0.4.0 avant d'ajouter le plugin `waf` ou un service gRPC.
    - Vos API reçoivent maintenant dans `X-Forwarded-Port` le port que le client a appelé : le plus souvent 80 ou 443, au
      lieu de 8000 ou 8443.
    - Le port HTTP de la gateway accepte aussi HTTP/2 sans TLS, pour les clients gRPC.
    - La gateway ne transmet l'en-tête `Upgrade` que pour WebSocket. Une demande de passage à un autre protocole continue
      sans lui. La gateway en est plus sûre : mettez d'abord à jour celles qui reçoivent des requêtes de clients en qui vous
      n'avez pas confiance.
    - Un script qui crée des workspaces ne doit envoyer que des champs connus : l'Admin API refuse les autres.

## Tous les réglages

La page [Réglages](settings.md) liste toutes les variables de la gateway et du control plane.
