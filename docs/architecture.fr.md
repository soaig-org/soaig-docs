---
title: "Architecture : gateway OpenResty et Go"
description: "Le fonctionnement de Soaig : des gateways sans base de données, un control plane en Go, des snapshots signés envoyés en gRPC et mTLS."
---

# Architecture

Soaig sépare le trafic de son administration. Les gateways servent les requêtes, le control plane gère
la configuration, et lui seul touche à la base de données.

<!-- diagram: architecture -->

## Composants

| Composant | Technologie | Rôle |
| --- | --- | --- |
| Gateway | OpenResty (NGINX et LuaJIT) | Exécute les plugins et transmet les requêtes |
| Control plane | Go, PostgreSQL | Vérifie et garde la configuration, sert l'Admin API |
| Portail d'admin | Application web | Client de l'Admin API, embarqué dans le control plane, prévu pour la v1.0 |

## Le chemin d'une requête

<!-- diagram: request -->

1. Le routeur choisit la route selon l'hôte, le chemin, la méthode et les en-têtes.
2. Les plugins d'accès identifient le consumer, puis appliquent ses droits et ses quotas.
3. Le répartiteur choisit une cible en bonne santé et lui transmet la requête.
4. La réponse passe par les plugins et part vers le client.
5. Les métriques et les journaux sont enregistrés après la réponse.

Aucune de ces étapes n'interroge PostgreSQL ou le control plane. Quand les quotas sont partagés, les gateways
comptent ensemble grâce à Redis ou Valkey, et chacune compte seule s'il s'arrête.

## Configuration sans interruption

Le control plane compile la configuration en un snapshot signé et versionné. Chaque gateway ouvre une
connexion gRPC protégée par mTLS, reçoit le snapshot, vérifie sa signature, puis bascule dessus pendant
que les requêtes en cours se terminent avec le précédent.

Si le control plane s'arrête, les gateways continuent de servir. Le dernier snapshot reste sur disque :
une gateway peut même redémarrer sans lui.

## Sur Kubernetes

Cette partie arrive avec le chart Helm, qui n'est pas encore publié. Les gateways trouvent le control plane par son nom
DNS et prouvent leur identité avec le jeton de leur ServiceAccount. Les nouveaux pods rejoignent la flotte d'eux-mêmes
quand la charge augmente. Voyez [où placer le control plane](deployment.md).
