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
| Portail d'admin | Application web | Client de l'Admin API, embarqué dans le control plane |

Voici ce qui tourne dans chaque conteneur, et ce que vous pouvez brancher autour. Le control plane alimente
autant de gateways que nécessaire. Les cadres en pointillés sont [optionnels](integrations.md).

<!-- diagram: components -->

Une gateway peut aussi [tourner seule](integrations.md#ce-quil-faut-vraiment-a-soaig), avec un fichier de configuration : elle n'a alors
besoin de rien de la moitié haute.

### Les connexions à ouvrir

| De | Vers | Port | Protocole |
| --- | --- | --- | --- |
| Vos clients | Gateway | 8000, 8443 | HTTP, HTTPS |
| Navigateur, `soaigctl`, scripts | Control plane | 8001 | HTTP |
| Agent de la gateway | Control plane | 8005 | gRPC sur mTLS |
| Control plane | PostgreSQL | 5432 | PostgreSQL |
| Prometheus | Gateway | 8100 | HTTP |
| Control plane | Marketplace, Let's Encrypt, si vous les utilisez | 443 | HTTPS |

Ce sont les ports par défaut, et les [réglages](settings.md) les changent. Seuls 8000 et 8443 sont faits pour internet. Gardez 8001 et
8100 privés. L'agent ouvre la connexion vers le control plane, qui n'appelle jamais une gateway : une gateway n'a pas de port à ouvrir
pour son administration.

## Léger par choix

La légèreté est la première règle de Soaig, et elle décide de ce qui entre dans le code :

- **Un petit cœur.** Il route, répartit la charge et termine le HTTPS. L'authentification, les quotas, les métriques, le WAF et
  l'IA sont des plugins.
- **Éteint par défaut.** Un plugin ne s'exécute que sur les requêtes des services, des routes ou des consumers où vous l'activez,
  ou du workspace si vous ne choisissez rien de plus petit.
- **Peu de pièces.** La gateway démarre avec un conteneur et un fichier. PostgreSQL ne vient qu'avec le control plane, et Redis
  que pour ce que plusieurs gateways partagent.
- **Votre propre liste.** `SOAIG_PLUGINS=key-auth,rate-limiting` limite une gateway à ces plugins. Elle refuse une configuration
  qui en utilise un autre. Un administrateur peut aussi [choisir les plugins de chaque
  workspace](admin-api.md#choisir-les-plugins-dun-workspace).

| Mesuré sur la version 0.11.0 | |
| --- | --- |
| Image de la gateway, à télécharger | 25 Mo, au lieu de 44 Mo dans la version 0.10.0 |
| Image du control plane avec le portail, à télécharger | 11 Mo |
| Mémoire d'une gateway au repos | Environ 28 Mo |

Les images sont celles pour amd64, compressées. La mémoire est celle du conteneur avec un worker et une route, sans trafic : elle
augmente avec les workers, la configuration et la charge.

L'image n'a que les 14 plugins dont la plupart des API ont besoin. Un administrateur installe les autres, comme `waf` ou `llm-proxy`,
depuis la [marketplace](marketplace.md), sans construire d'image : vous ne portez que ce que vous utilisez.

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

Avec le [chart Helm](deployment.md#installer-le-chart), les gateways trouvent le control plane par son nom
DNS et prouvent leur identité avec le jeton de leur ServiceAccount. Les nouveaux pods rejoignent la flotte d'eux-mêmes
quand la charge augmente. Voyez [où placer le control plane](deployment.md).
