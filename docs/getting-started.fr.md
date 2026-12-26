---
title: "Démarrage rapide : une API Gateway avec Docker"
description: "Lancez Soaig sur votre ordinateur avec Docker en quelques minutes, publiez une API avec une clé et un quota, et suivez-la dans le portail."
---

# Démarrage rapide

Lancez Soaig sur votre ordinateur, publiez une première API avec une clé et un quota, puis retrouvez-la dans le portail.

!!! warning "Première version"
    La version 0.8 sert à essayer Soaig. Il ne sera pas prêt pour la production avant la version 1.0.

Pour regarder d'abord sans rien installer, ouvrez la [démo en ligne](https://demo.soaig.org/index.fr.html) : une vraie gateway devant
une API d'exemple, que vous pouvez seulement lire.

Il vous faut Docker avec Compose v2, un terminal (sous Windows, celui de WSL), et les ports 8000 et 8001 libres.

## 1. Lancer Soaig

```bash
mkdir soaig && cd soaig
curl -fsSLO https://soaig.org/assets/quick-start/compose.yaml
echo "SOAIG_ADMIN_TOKEN=$(openssl rand -hex 32)" > .env
docker compose up --detach --wait
```

Le [fichier Compose](assets/quick-start/compose.yaml) lance les images publiées : une gateway, le control plane avec son portail,
PostgreSQL, et `hello`, une petite API de test. La troisième ligne crée votre jeton d'administrateur, dans le fichier `.env`.

## 2. Publier une API

Ce fichier envoie `/hello` vers l'API de test, demande une clé, et accepte 5 requêtes par minute :

```bash
cat > hello.yaml <<'EOF'
format: soaig/v1

services:
  - { name: hello, host: hello, port: 80 }

routes:
  - { name: hello, service: hello, paths: [/hello] }

consumers:
  - { name: my-app }

keys:
  # SHA-256 of "demo-key-do-not-use-in-production"
  - name: my-app-key
    consumer: my-app
    sha256: 4c9c103750da7864e8841dded84364f347c3d247a4dd2c91398edcc980dbfd82

plugins:
  - { name: hello-key, plugin: key-auth, route: hello }
  - name: hello-quota
    plugin: rate-limiting
    route: hello
    config:
      limits:
        - { window: minute, limit: 5 }
EOF
docker compose run --rm -T soaigctl apply - < hello.yaml
```

`soaigctl`, la ligne de commande de Soaig, l'envoie au control plane. La gateway l'applique en quelques secondes, sans redémarrage.

## 3. L'appeler

```bash
curl -H 'X-API-Key: demo-key-do-not-use-in-production' http://localhost:8000/hello
```

L'API de test répond par une description de la requête reçue. La gateway répond à sa place :

- sans la clé, avec un statut `401` ;
- à partir de la sixième requête dans la même minute, avec un statut `429`.

## 4. Ouvrir le portail

Ouvrez <http://localhost:8001/portal/>, choisissez **Se connecter avec le jeton d'administrateur**, et collez la valeur qui est dans
`.env`. Vous y retrouvez le service, la route et les plugins que vous venez de créer, et vous pouvez les modifier. Le
[manuel](portal.md) montre chaque écran.

## Placer votre propre API derrière

Pour une API qui tourne sur votre ordinateur, la gateway l'appelle `host.docker.internal`. Changez le service dans `hello.yaml`,
ici pour le port 3000 :

```yaml
services:
  - { name: hello, host: host.docker.internal, port: 3000 }
```

Sous Linux, cette API doit écouter sur `0.0.0.0`, pas seulement sur `127.0.0.1`. Regardez ce qui changerait, puis appliquez :

```bash
docker compose run --rm -T soaigctl apply --dry-run - < hello.yaml
docker compose run --rm -T soaigctl apply - < hello.yaml
```

!!! warning "Une section est complète"
    Une section présente dans le fichier remplace l'existante : ce qu'elle ne liste pas est supprimé. Une
    section absente n'est pas touchée. Regardez d'abord la simulation (`--dry-run`).

Vous pouvez aussi changer un objet à la fois, dans le [portail](portal.md) ou avec l'[Admin API](admin-api.md).

## Arrêter

| Commande | Effet |
| --- | --- |
| `docker compose down` | Arrête tout et garde les données |
| `docker compose down --volumes` | Arrête tout et supprime les données |

## Sans control plane

Une gateway peut aussi tourner seule, depuis un fichier, sans base de données. Arrêtez d'abord le démarrage rapide : elle utilise
le même port. Cette gateway publie httpbin.org sur `/httpbin` :

```bash
cat > soaig.yaml <<'EOF'
format: soaig/v1
services:
  - { name: httpbin, protocol: https, host: httpbin.org }
routes:
  - { name: httpbin, service: httpbin, paths: [/httpbin] }
EOF
docker run --rm -p 8000:8000 -e SOAIG_CONFIG=/soaig.yaml \
  -v "$PWD/soaig.yaml:/soaig.yaml:ro" ltoinel/soaig-gateway:0.8.0
```

Puis, dans un autre terminal :

```bash
curl http://localhost:8000/httpbin/get
```

| Mode | Ce que vous lancez | Adapté à |
| --- | --- | --- |
| Autonome | La gateway et un fichier, lu au démarrage | Un premier essai, une petite installation |
| Connecté | Des gateways, un control plane et PostgreSQL | Plusieurs gateways, des changements sans redémarrage |

## Depuis les sources

Pour modifier le code de Soaig, lancez-le depuis son dépôt. Il vous faut Git, et la première construction est plus longue :

```bash
git clone https://github.com/soaig-org/soaig-core
cd soaig-core
./start.sh
```

Le jeton du portail est alors dans `deploy/dev/.env`. `./start.sh --obs` ajoute Prometheus et Grafana, et `./start.sh help` liste
les autres commandes. Le [guide de développement](https://github.com/soaig-org/soaig-core/blob/main/docs/development.md) fait le
tour du code.

## Si le démarrage échoue

- `port is already allocated` ou `address already in use` : choisissez d'autres ports, par exemple avec
  `SOAIG_GATEWAY_PORT=9000 SOAIG_ADMIN_PORT=9001 docker compose up --detach --wait`.
- `create the file .env first` : lancez les commandes dans le dossier de `compose.yaml`, après celle qui crée `.env`.
- Autre chose : `docker compose logs` dit pourquoi.

Toujours bloqué ? Demandez sur [Discord](https://discord.gg/WNWESv4jex) ou ouvrez une
[issue](https://github.com/soaig-org/soaig-core/issues).

La suite : [où placer le control plane](deployment.md) pour une vraie installation, puis contrôles de santé, HTTPS et quotas
partagés dans [Exploiter Soaig](operations.md).
