---
description: "Démarrer avec Soaig : état des images, modes de déploiement et environnement de développement."
---

# Démarrer

!!! warning "Aucune image publiée pour l'instant"
    Les images Docker ci-dessous arrivent avec la v0.1. D'ici là, suivez
    [soaig-core](https://github.com/soaig-org/soaig-core) : son README indique ce qui se lance déjà
    depuis les sources.

## Choisir un mode

| Mode | Ce que vous lancez | Adapté à |
| --- | --- | --- |
| Autonome | La gateway et un fichier de configuration | Un premier essai, une petite installation, une configuration pilotée par Git |
| Connecté | Des gateways, un control plane et PostgreSQL | La production, avec ou sans portail d'admin |

En mode autonome, la gateway lit son fichier et n'a besoin de rien d'autre. En mode connecté, elle
reçoit sa configuration du control plane, et continue de servir s'il s'arrête.

## Les images

| Image | Contenu |
| --- | --- |
| `ltoinel/soaig-gateway` | La gateway et les plugins officiels |
| `ltoinel/soaig-control-plane` | L'Admin API et le portail d'admin |

Les deux images porteront le même numéro de version, pour amd64 et arm64.

## Environnement de développement

Les sources seront livrées avec un script `start.sh` qui lance tout le projet dans des conteneurs.
Docker est le seul prérequis : ni Go, ni Lua, ni Node ne sont à installer.

## Ensuite

- [Architecture](architecture.md) : le rôle de chaque composant
- [Plugins](plugins.md) : les règles que vous pouvez appliquer
