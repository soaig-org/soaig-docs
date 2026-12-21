---
title: "Admin API : configurer la gateway en REST"
description: "L'Admin API de Soaig : authentification, ressources, exemples avec curl et état des gateways."
---

# Admin API

Le control plane sert une API REST, que `soaigctl` utilise aussi. Son contrat complet est
[`api/openapi.yaml`](https://github.com/soaig-org/soaig-core/blob/main/api/openapi.yaml), également servi
par un control plane lancé, à l'adresse `/openapi.yaml`.

!!! warning "Gardez-la privée"
    L'Admin API parle HTTP en clair. Laissez-la sur un réseau privé ou derrière un proxy TLS. Elle n'a pour
    l'instant qu'un jeton d'administrateur : les utilisateurs et les rôles viendront plus tard.

## Premier appel

En développement, `start.sh` crée le jeton :

```bash
export SOAIG_ADMIN_TOKEN=$(sed -n 's/^SOAIG_ADMIN_TOKEN=//p' deploy/dev/.env)
curl -X POST http://localhost:8001/v1/workspaces/default/services \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"name": "httpbin", "protocol": "https", "host": "httpbin.org"}'
```

## Ressources

Elles se trouvent sous `/v1/workspaces/{workspace}/`. Chacune peut être listée, créée, lue, remplacée et
supprimée.

| Ressource | Ce que c'est |
| --- | --- |
| `services` | Une API derrière la gateway |
| `routes` | Les requêtes qui vont vers un service |
| `upstreams` | Un ensemble d'adresses qui se partagent le trafic d'un service |
| `consumers` | Une application ou une personne qui appelle les API |
| `keys` | Une clé d'API d'un consumer |
| `plugins` | Un [plugin](plugins.md), rattaché à un workspace, un service, une route ou un consumer |

`PUT /v1/workspaces/{workspace}/config` applique un fichier entier d'un coup. Avec `?dry_run=true`, il
liste seulement les changements.

## Vérifiée avant d'être enregistrée

Un changement est vérifié dans son ensemble. Une configuration qu'une gateway ne pourrait pas exécuter est
refusée, avec la liste de ses problèmes. Une fois acceptée, elle publie une nouvelle version, que les
gateways appliquent en quelques secondes.

## État de la plateforme

| Adresse | Ce qu'elle indique |
| --- | --- |
| `GET /v1/data-planes` | Les gateways et leur état |
| `GET /v1/snapshot` | La version de la configuration active |
| `GET /v1/plugins` | Les plugins disponibles et le schéma de leur configuration |
| `GET /healthz`, `GET /readyz` | Si le processus tourne, si la base de données répond |
