---
title: "Démarrer : une API Gateway avec Docker"
description: "Lancez Soaig avec Docker en quelques minutes, appelez une API protégée, puis changez la configuration."
---

# Démarrer

!!! warning "Version de développement"
    Aucune image n'est encore publiée : `start.sh` construit Soaig depuis ses sources et n'a besoin que
    de Docker. Ne l'utilisez pas en production.

## Lancer

```bash
git clone https://github.com/soaig-org/soaig-core
cd soaig-core
./start.sh
```

Cette commande lance une gateway, le control plane, PostgreSQL, Valkey et une API de test, avec la configuration
d'[`examples/orders.yaml`](https://github.com/soaig-org/soaig-core/blob/main/examples/orders.yaml) : une
route, une clé d'API, un quota et des métriques.

## Appeler l'API

```bash
curl -H 'X-API-Key: demo-key-do-not-use-in-production' http://localhost:8000/orders/42
```

Sans la clé, la gateway refuse la requête.

| Adresse | Ce qu'elle sert |
| --- | --- |
| `http://localhost:8000` | La gateway |
| `http://localhost:8001` | L'[Admin API](admin-api.md) |
| `http://localhost:8100/metrics` | Les métriques de la gateway |

## Changer la configuration

La configuration est un fichier YAML que vous pouvez garder dans Git. Celui-ci pose un quota sur une API :

```yaml
format: soaig/v1

services:
  - name: orders
    host: orders.internal
    port: 8080

routes:
  - name: orders
    service: orders
    paths: [/orders]

plugins:
  - name: orders-quota
    plugin: rate-limiting
    route: orders
    config:
      limits:
        - { window: second, limit: 20 }
```

`soaigctl` le vérifie, montre ce qui changerait, puis l'applique. D'ici la première version, construisez-le
avec Go :

```bash
go build -o /usr/local/bin/soaigctl ./cmd/soaigctl
export SOAIG_ADMIN_TOKEN=$(sed -n 's/^SOAIG_ADMIN_TOKEN=//p' deploy/dev/.env)

soaigctl validate soaig.yaml
soaigctl apply --dry-run soaig.yaml
soaigctl apply soaig.yaml
```

!!! warning "Une section est complète"
    Une section présente dans le fichier remplace l'existante : ce qu'elle ne liste pas est supprimé. Une
    section absente n'est pas touchée. Regardez d'abord la simulation (`--dry-run`).

Vous pouvez aussi changer un objet à la fois avec l'[Admin API](admin-api.md).

## Sans control plane

Une gateway peut tourner seule, depuis un fichier, sans base de données :

```bash
./start.sh --standalone
```

| Mode | Ce que vous lancez | Adapté à |
| --- | --- | --- |
| Autonome | La gateway et un fichier, lu au démarrage | Un premier essai, une petite installation |
| Connecté | Des gateways, un control plane et PostgreSQL | Plusieurs gateways, des changements sans redémarrage |

## Autres commandes

| Commande | Effet |
| --- | --- |
| `./start.sh --obs` | Lance aussi Prometheus et Grafana |
| `./start.sh logs` | Suit les journaux |
| `./start.sh stop` | Arrête tout et garde les données |
| `./start.sh reset` | Arrête tout et supprime les données |

La suite : contrôles de santé, HTTPS et quotas partagés, dans [Exploiter Soaig](operations.md).
