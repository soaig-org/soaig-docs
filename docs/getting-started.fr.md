---
title: "Démarrer : une API Gateway avec Docker"
description: "Lancez Soaig avec Docker en quelques minutes, appelez une API protégée, puis changez la configuration."
---

# Démarrer

!!! warning "Première version"
    La version 0.5 sert à essayer Soaig. Il ne sera pas prêt pour la production avant la version 1.0.

Il vous faut Git, Docker avec Compose v2, et les ports 8000, 8001 et 8100 libres sur votre machine.

## Lancer

```bash
git clone https://github.com/soaig-org/soaig-core
cd soaig-core
./start.sh
```

Le script construit Soaig depuis ses sources, puis lance une gateway, le control plane, PostgreSQL, Valkey et une API de test, avec la
configuration d'[`examples/orders.yaml`](https://github.com/soaig-org/soaig-core/blob/main/examples/orders.yaml) : une
route, une clé d'API, un quota et des métriques.

## Appeler l'API

```bash
curl -H 'X-API-Key: demo-key-do-not-use-in-production' http://localhost:8000/orders/42
```

L'API de test répond par une description de la requête reçue. Sans la clé, la gateway répond à sa place,
avec un statut `401` :

```json
{"error": {"code": "unauthorized", "message": "An API key is required."}}
```

| Adresse | Ce qu'elle sert |
| --- | --- |
| `http://localhost:8000` | La gateway |
| `http://localhost:8001/portal/` | Le [portail d'admin](portal.md). Son jeton est dans `deploy/dev/.env` |
| `http://localhost:8001` | L'[Admin API](admin-api.md) |
| `http://localhost:8100/metrics` | Les métriques de la gateway |

## Changer la configuration

La configuration est un fichier YAML que vous pouvez garder dans Git. Celui-ci pose un quota sur une API.
Remplacez `orders.internal` et `8080` par l'adresse de la vôtre :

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

`soaigctl` le vérifie, montre ce qui changerait, puis l'applique. Téléchargez-le depuis la
[dernière version](https://github.com/soaig-org/soaig-core/releases/latest), pour Linux, macOS ou Windows, ou
construisez-le avec Go dans le dossier de soaig-core :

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

Vous pouvez aussi changer un objet à la fois, dans le [portail](portal.md) ou avec l'[Admin API](admin-api.md).

## Sans control plane

Une gateway peut tourner seule, depuis un fichier, sans base de données. Celle-ci publie httpbin.org sur
`/httpbin`, avec l'[image de la gateway](https://hub.docker.com/r/ltoinel/soaig-gateway) :

```bash
cat > soaig.yaml <<'EOF'
format: soaig/v1
services:
  - { name: httpbin, protocol: https, host: httpbin.org }
routes:
  - { name: httpbin, service: httpbin, paths: [/httpbin] }
EOF
docker run --rm -p 8000:8000 -e SOAIG_CONFIG=/soaig.yaml \
  -v "$PWD/soaig.yaml:/soaig.yaml:ro" ltoinel/soaig-gateway:0.6.0
```

Elle utilise le même port que `start.sh` : lancez d'abord `./start.sh stop`. Puis, dans un autre terminal :

```bash
curl http://localhost:8000/httpbin/get
```

| Mode | Ce que vous lancez | Adapté à |
| --- | --- | --- |
| Autonome | La gateway et un fichier, lu au démarrage | Un premier essai, une petite installation |
| Connecté | Des gateways, un control plane et PostgreSQL | Plusieurs gateways, des changements sans redémarrage |

Pour le mode connecté, voyez [où placer le control plane](deployment.md).

## Autres commandes

| Commande | Effet |
| --- | --- |
| `./start.sh --standalone` | Lance la gateway seule, sur le même exemple |
| `./start.sh --obs` | Lance aussi Prometheus et Grafana |
| `./start.sh logs` | Suit les journaux |
| `./start.sh stop` | Arrête tout et garde les données |
| `./start.sh reset` | Arrête tout et supprime les données |

## Si le démarrage échoue

- `Docker is not running` : démarrez Docker, puis relancez le script.
- `The gateway has no configuration` : `./start.sh logs` dit pourquoi.
- Vous voulez repartir de zéro : `./start.sh reset`, qui supprime les données, puis `./start.sh`.

Toujours bloqué ? Demandez sur [Discord](https://discord.gg/WNWESv4jex) ou ouvrez une
[issue](https://github.com/soaig-org/soaig-core/issues).

La suite : contrôles de santé, HTTPS et quotas partagés, dans [Exploiter Soaig](operations.md).
