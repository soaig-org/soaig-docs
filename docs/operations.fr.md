---
title: "Exploiter la gateway : TLS, santé, quotas"
description: "Exploiter Soaig : contrôles de santé, certificats HTTPS par hôte, quotas partagés entre gateways, répartiteurs de charge et réglages."
---

# Exploiter Soaig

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

## HTTPS

| Variable | Ce qu'elle donne |
| --- | --- |
| `SOAIG_TLS_CERTIFICATE`, `SOAIG_TLS_KEY` | Fichiers du certificat par défaut. Ils ouvrent le port 8443 |
| `SOAIG_CERTIFICATES_DIR` | Dossier des certificats par hôte : `<nom>/tls.crt` et `<nom>/tls.key` |

Remplacez un fichier pour renouveler un certificat : la gateway l'applique en moins de 10 secondes, sans
redémarrage. L'obtention automatique des certificats (ACME) n'est pas encore disponible.

## Quotas partagés entre gateways

Par défaut, chaque gateway compte de son côté. Pour compter ensemble :

1. Réglez `SOAIG_REDIS_URL` sur chaque gateway, avec l'adresse d'un Redis ou d'un Valkey, comme
   `rediss://user:password@redis:6379/0`. Redis Cluster n'est pas encore pris en charge.
2. Ajoutez `shared: true` au plugin [rate-limiting](plugins.md#rate-limiting).

Les gateways se synchronisent en arrière-plan : une limite peut donc être dépassée pendant un quart de
seconde. Si Redis s'arrête, le trafic continue et chaque gateway compte seule.

## Derrière un répartiteur de charge

Donnez à `SOAIG_TRUSTED_PROXIES` les adresses de vos répartiteurs, comme `10.0.0.0/8`. La gateway lit alors
l'adresse du client dans `X-Forwarded-For`. Elle ignore cet en-tête s'il vient de quelqu'un d'autre.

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
ajoutez une gateway. Une gateway est aussi saturée quand les clients occupent la moitié des connexions, car chaque requête
vers un service en prend une deuxième.

Si vous limitez le conteneur à une partie d'un processeur, comme 0,8 pour un worker, regardez les chiffres :
l'avertissement peut ne pas venir.

## Mettre à jour

1. Sauvegardez la base, par exemple avec `pg_dump` : revenir à une version plus ancienne n'est pas pris en charge une fois
   son schéma modifié.
2. Lancez la nouvelle version du control plane. Il met le schéma à jour tout seul. En cas d'échec, rien ne change et il ne
   démarre pas.
3. Lancez la nouvelle version des gateways. Les autres continuent de servir pendant ce temps.
4. N'utilisez les nouveaux plugins et réglages qu'une fois toutes les gateways à jour. Une gateway plus ancienne refuse
   une configuration qui en contient, et garde la précédente.

!!! warning "De la 0.2.0 à la 0.3.0"
    La gateway réessaie maintenant aussi après un 502, 503 ou 504 : un service en panne peut recevoir un `GET` jusqu'à 3
    fois. Réglez `retries: 0` sur un service ou une route pour l'éviter. Les corps jusqu'à 1 Mo restent maintenant en
    mémoire : la gateway peut donc en utiliser plus.

## Tous les réglages

Les variables de la gateway et du control plane sont listées dans le
[README de soaig-core](https://github.com/soaig-org/soaig-core#settings).

!!! warning "Deux ports à garder privés"
    L'Admin API et le portail (8001) et le port d'état de la gateway (8100) ne doivent pas être joignables depuis internet.
