---
description: "Le fonctionnement de Soaig : des gateways sans base de données, un control plane en Go, des snapshots signés envoyés en gRPC et mTLS."
---

# Architecture

Soaig sépare le trafic de son administration. Les gateways servent les requêtes, le control plane gère
la configuration, et lui seul touche à la base de données.

```text
Portail d'admin ──► Control plane ──► Gateways ──► Vos API
(optionnel)         Admin API, Go     NGINX, Lua   et serveurs MCP
                    PostgreSQL        sans base
```

## Composants

| Composant | Technologie | Rôle |
| --- | --- | --- |
| Gateway | OpenResty (NGINX et LuaJIT) | Exécute les plugins et transmet les requêtes |
| Control plane | Go, PostgreSQL | Vérifie et garde la configuration, sert l'Admin API |
| Portail d'admin | Application web | Client de l'Admin API, embarqué dans le control plane, prévu pour la v1.0 |

## Le chemin d'une requête

1. Le routeur choisit la route selon l'hôte, le chemin, la méthode et les en-têtes.
2. Les plugins d'accès identifient le consumer, puis appliquent ses droits et ses quotas.
3. Le répartiteur choisit une cible et lui transmet la requête.
4. La réponse passe par les plugins et part vers le client.
5. Les métriques et les journaux sont enregistrés après la réponse.

Aucune de ces étapes n'interroge une base de données ou le control plane.

## Configuration sans interruption

Le control plane compile la configuration en un snapshot signé et versionné. Chaque gateway ouvre une
connexion gRPC protégée par mTLS, reçoit le snapshot, vérifie sa signature, puis bascule dessus pendant
que les requêtes en cours se terminent avec le précédent.

Si le control plane s'arrête, les gateways continuent de servir. Le dernier snapshot reste sur disque :
une gateway peut même redémarrer sans lui.

## Sur Kubernetes

Cette partie est prévue, pas encore construite. Les gateways trouveront le control plane par son nom DNS et prouveront leur identité avec le jeton de leur
ServiceAccount. Les nouveaux pods rejoindront la flotte d'eux-mêmes quand la charge augmente.
