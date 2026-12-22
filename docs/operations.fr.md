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

## Mettre à jour

1. Sauvegardez la base, par exemple avec `pg_dump` : revenir à une version plus ancienne n'est pas pris en charge une fois
   son schéma modifié.
2. Lancez la nouvelle version du control plane. Il met le schéma à jour tout seul. En cas d'échec, rien ne change et il ne
   démarre pas.
3. Lancez la nouvelle version des gateways. Les autres continuent de servir pendant ce temps.

## Tous les réglages

Les variables de la gateway et du control plane sont listées dans le
[README de soaig-core](https://github.com/soaig-org/soaig-core#settings).

!!! warning "Deux ports à garder privés"
    L'Admin API et le portail (8001) et le port d'état de la gateway (8100) ne doivent pas être joignables depuis internet.
