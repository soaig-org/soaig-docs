---
title: "Démarrage rapide : une API Gateway avec Docker"
description: "Lancez Soaig avec Docker en trois commandes, sur un ordinateur ou un serveur, et publiez une première API avec une clé depuis le portail."
---

# Démarrage rapide

Lancez Soaig sur votre ordinateur ou sur un serveur, créez votre compte, et publiez une première API protégée par une clé.

!!! warning "Première version"
    La version 0.12 sert à essayer Soaig. Il ne sera pas prêt pour la production avant la version 1.0.

Pour regarder d'abord sans rien installer, ouvrez la [démo en ligne](https://demo.soaig.org/) : une vraie gateway devant
une API d'exemple, que vous pouvez seulement lire.

Il vous faut Docker avec Compose v2, un terminal (sous Windows, celui de WSL), et les ports 8000, 8001 et 8443 libres.

## 1. Lancer Soaig

```bash
mkdir soaig && cd soaig
curl -fsSLO https://soaig.org/compose.yaml
docker compose up --detach --wait
```

Le [fichier Compose](compose.yaml) lance les images publiées : une gateway, le control plane avec son portail, et PostgreSQL. Il n'y a
rien à remplir, et tout n'écoute que sur votre machine. Les conteneurs n'ont que les droits nécessaires : un système de
fichiers en lecture seule, aucune capacité de Linux, et au plus 2 Go de mémoire et 512 processus chacun. Relevez ces limites dans le
fichier pour une grande installation.

## 2. Créer votre compte

```bash
docker compose exec control-plane soaig-control-plane admin-link
```

Ouvrez le lien que cette commande écrit, et choisissez votre nom et votre mot de passe : vous êtes le premier administrateur. Le lien
marche une fois, pendant une heure. Si vous perdez un jour votre mot de passe, la même commande donne un nouveau lien.

À votre prochaine connexion, le portail vous demande de scanner un code QR avec une application d'authentification : un mot de passe seul ne
suffit pas. Un administrateur peut [changer cette règle](admin-api.md#double-authentification).

## 3. Publier une API

Dans le portail, choisissez **Publier une API**. Donnez l'adresse de votre API, ou prenez l'exemple si vous n'en avez pas sous la main.
Gardez le chemin `/hello` et la clé : Soaig crée tout d'un coup.

Pour une API qui tourne sur la même machine, écrivez `host.docker.internal` au lieu de `localhost`, comme
`http://host.docker.internal:3000`. Sous Linux, cette API doit écouter sur `0.0.0.0`, pas seulement sur `127.0.0.1`.

## 4. L'appeler

Le portail montre votre clé, une seule fois, et la commande `curl` à copier. Sans la clé, la gateway répond à la place de l'API, avec
un statut `401`.

## 5. Limiter les appels

Ouvrez le service, puis son onglet **Plugins**, et ajoutez `rate-limiting` avec une limite de 5 appels par minute : le sixième reçoit
un statut `429`. Le [catalogue](plugins.md) présente les autres plugins, et le [manuel](portal.md) montre chaque écran.

La page **Configuration** montre tout le workspace dans un seul fichier, à garder dans Git ou à modifier. La même limite s'y trouve :

```yaml
plugins:
  - name: hello-quota
    plugin: rate-limiting
    service: hello
    config:
      limits:
        - { window: minute, limit: 5 }
```

[`soaigctl`](configuration.md#la-ligne-de-commande), la ligne de commande de Soaig, applique le même fichier.

## Sur un serveur

Le même fichier suffit. Ouvrez la gateway au réseau avec un fichier `.env` à côté de lui :

```bash
cat > .env <<'EOF'
SOAIG_GATEWAY_ADDRESS=0.0.0.0
SOAIG_GATEWAY_PORT=80
SOAIG_GATEWAY_HTTPS_PORT=443
EOF
docker compose up --detach --wait
```

Le portail reste privé : il parle en HTTP simple, et n'accepte alors que les connexions depuis `localhost`. Joignez-le depuis votre ordinateur par un tunnel, puis ouvrez
<http://localhost:8001/portal/> :

```bash
ssh -L 8001:localhost:8001 user@server.example.com
```

Pour le HTTPS de vos API, voyez [Exploiter Soaig](operations.md). Sauvegardez la base et les clés de l'installation, toujours
ensemble, et gardez les deux fichiers en lieu sûr :

```bash
docker compose exec -T postgres pg_dump -U soaig soaig > database.sql
docker compose cp control-plane:/etc/soaig/tls - > keys.tar
```

Pour les restaurer dans une installation vide, avant son premier démarrage :

```bash
docker compose create
docker run --rm -i -v soaig_keys:/etc/soaig/tls postgres:17-alpine tar -x -C /etc/soaig < keys.tar
docker compose up --detach --wait postgres
docker compose exec -T postgres psql -qU soaig soaig < database.sql
docker compose up --detach --wait
```

Pour des gateways sur plusieurs machines, voyez [où placer le control plane](deployment.md).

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
  -v "$PWD/soaig.yaml:/soaig.yaml:ro" ghcr.io/soaig-org/soaig-gateway:0.12.0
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
- `Le lien est faux, a déjà servi ou a expiré` : relancez la commande de l'étape 2.
- `holds no key` : les clés de cette base sont perdues. Restaurez-en votre copie, comme [sur un serveur](#sur-un-serveur).
- Autre chose : `docker compose logs` dit pourquoi.

Toujours bloqué ? Demandez sur [Discord](https://discord.gg/WNWESv4jex) ou ouvrez une
[issue](https://github.com/soaig-org/soaig-core/issues).

La suite : [où placer le control plane](deployment.md) pour une vraie installation, puis contrôles de santé, HTTPS et quotas
partagés dans [Exploiter Soaig](operations.md).
