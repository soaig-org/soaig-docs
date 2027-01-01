---
title: "Services, routes et soaigctl"
description: "Décrire vos API à Soaig : services, routes, upstreams, consumers et clés, comment une requête trouve sa route, et les commandes de soaigctl."
---

# Services et routes

Un **service** est une de vos API. Une **route** dit quelles requêtes vont vers lui. Écrivez-les dans un fichier YAML, dans le
[portail](portal.md) ou avec l'[Admin API](admin-api.md) : les champs sont les mêmes partout.

```yaml
format: soaig/v1

services:
  - name: orders
    protocol: https
    host: orders.internal
    path: /api

routes:
  - name: orders
    service: orders
    hosts: [api.example.com, "*.shop.example.com"]
    paths: [/orders]
```

Un appel à `https://api.example.com/orders/42` arrive sur `https://orders.internal/api/42`.

## Quelle route prend une requête

Une route a au moins des hôtes ou des chemins. Elle prend une requête qui remplit **toutes** ses conditions :

| Champ | Ce qui correspond |
| --- | --- |
| `hosts` | Un hôte exact, ou `*.example.com` pour tous les hôtes sous `example.com`, mais pas `example.com` lui-même. Sans aucun, tous les hôtes, ou ceux [réservés au workspace](admin-api.md#reserver-des-hotes-a-un-workspace) |
| `paths` | Le début du chemin, par segments entiers : `/orders` prend `/orders` et `/orders/42`, pas `/orders-old` |
| `path_type` | `prefix`, par défaut. Avec `exact`, `/orders` ne prend que `/orders`, pas `/orders/42` ni `/orders/`. Depuis la version 0.8.0 |
| `schemes` | `[http]` ou `[https]` : la façon dont le client appelle. Sans lui, les deux. Depuis la version 0.10.0 |
| `methods` | Une des méthodes, comme `[GET, HEAD]`. Sans aucune, toutes |
| `headers` | Chaque en-tête, avec une de ses valeurs : `{ X-Version: [beta, next] }` |

Quand plusieurs routes correspondent, la plus précise gagne, dans cet ordre :

1. Un hôte exact, puis l'hôte avec un `*` le plus long, puis une route sans hôte.
2. Un chemin exact, puis le chemin le plus long.
3. La plus grande `priority`, qui vaut `0` par défaut.
4. Le plus de conditions sur les en-têtes, puis une condition sur la méthode.

Une requête sans route reçoit un `404`, avec le code `route_not_found`.

## Ce que reçoit votre API

| Champ de la route | Par défaut | Effet |
| --- | --- | --- |
| `strip_path` | `true` | Retire le chemin de la route avant l'appel : `/orders/42` devient `/42`. `false` le garde |
| `preserve_host` | `false` | Envoie le `Host` du client, au lieu de celui du service |

Le `path` du service est ensuite ajouté devant. Votre API reçoit aussi `X-Forwarded-For`, `X-Forwarded-Host`, `X-Forwarded-Port` et
`X-Forwarded-Proto`, qui disent ce que le client a appelé.

## Les champs d'un service

| Champ | Par défaut | Sens |
| --- | --- | --- |
| `name` | obligatoire | Unique dans le workspace. Il ne change jamais |
| `host` | obligatoire | Nom de votre API. C'est aussi l'en-tête `Host` et le nom vérifié dans son certificat |
| `protocol` | `http` | `http`, `https`, `grpc` ou `grpcs`. WebSocket marche avec les deux premiers |
| `client_certificate` | aucun | Certificat que la gateway présente à l'API, pour le [TLS mutuel](operations.md#tls-mutuel-mtls) |
| `authorities` | les publiques | Qui signe le certificat de l'API, en PEM. Avec `https` |
| `workspace_authority` | `false` | Accepte les [certificats que Soaig a signés](internal-certificates.md) pour les serveurs du workspace, à côté de `authorities`. Avec `https` |
| `port` | 80, ou 443 avec TLS | Port de votre API |
| `path` | `/` | Ajouté devant tous les chemins |
| `upstream` | aucun | [Plusieurs adresses](operations.md#controles-de-sante) qui se partagent le trafic, à la place de `host` |
| `enabled` | `true` | `false` [arrête le service](operations.md#arreter-un-service-un-moment) : ses requêtes reçoivent un `503` |
| `notes` | aucune | Ce qu'il faut savoir sur lui, en 4 096 caractères au plus |

Une route et un consumer ont aussi des `notes` : pourquoi il existe, à qui s'adresser, que vérifier avant un changement. Tous ceux qui
lisent le workspace les voient : n'y écrivez aucun secret. Les gateways ne les reçoivent jamais.

Un service a aussi ses [délais et ses nouvelles tentatives](operations.md#delais-et-nouvelles-tentatives), et sa
[taille maximale de requête](operations.md#taille-maximale-des-requetes). Une route a aussi `enabled`, et peut remplacer les délais et les
nouvelles tentatives.

Dans un upstream, chaque cible a un `weight` de 0 à 100, `1` par défaut. Une cible de poids double reçoit deux fois plus de requêtes, et
`0` ne lui envoie plus rien.

## Consumers et clés

Un **consumer** est une application, un partenaire ou une personne qui appelle vos API. Un plugin comme
[`key-auth`](plugins/access.md#key-auth) le reconnaît.

```yaml
consumers:
  - name: mobile-app
    custom_id: "4821"
    groups: [partners]

keys:
  - name: mobile-app-2026
    consumer: mobile-app
    sha256: 4c9c103750da7864e8841dded84364f347c3d247a4dd2c91398edcc980dbfd82
    expires_at: "2027-01-01T00:00:00Z"
```

- `custom_id` est son identifiant dans vos propres systèmes. Le plugin [`jwt`](plugins/access.md#jwt) peut le trouver par cette valeur.
- `groups` donne des droits, avec le plugin [`acl`](plugins/access.md#acl).
- Une clé n'est jamais stockée : le fichier ne contient que son SHA-256. `soaigctl key` crée une clé et donne cette empreinte.

Les [plugins](plugins.md) vont dans le même fichier, liés au workspace, à un service, à une route ou à un consumer.

## La ligne de commande

`soaigctl` est un seul programme, sans rien à installer autour. Prenez-le dans les
[releases de soaig-core](https://github.com/soaig-org/soaig-core/releases), ou utilisez celui de l'image de la gateway.

| Commande | Ce qu'elle fait |
| --- | --- |
| `soaigctl validate soaig.yaml` | Vérifie des fichiers, sans rien appeler |
| `soaigctl apply --dry-run soaig.yaml` | Montre ce qui changerait |
| `soaigctl apply soaig.yaml` | Amène le workspace à l'état du fichier |
| `soaigctl key` | Crée une clé d'API et son empreinte |
| `soaigctl tools orders openapi.yaml` | Transforme un document OpenAPI en [outils MCP](ai-gateway.md#exposer-une-api-en-un-clic) |
| `soaigctl join-token`, `soaigctl remove-gateway` | [Ajoute une gateway](deployment.md#2-lancer-une-gateway), ou [en refuse une](deployment.md#refuser-une-gateway-volee) |
| `soaigctl certs` | Émet ou refuse les [certificats des gateways](deployment.md#avec-des-fichiers-plutot-que-des-jetons), sans jeton |
| `soaigctl plugin install` | Installe un plugin de la [marketplace](marketplace.md) pour une gateway sans control plane |

`apply` lit l'adresse du control plane dans `SOAIG_ADMIN_URL`, `http://localhost:8001` par défaut, et un jeton dans
`SOAIG_ADMIN_TOKEN`. Un fichier peut nommer son `workspace` : sans lui, c'est `default`.

!!! warning "Une section est complète"
    Une section présente dans le fichier remplace celle qui existe : ce qu'elle ne liste pas est supprimé. Une section absente n'est pas
    touchée. Regardez d'abord la simulation.

`validate` ne connaît que les plugins de l'image. Pour un fichier avec des plugins de la
[marketplace](marketplace.md), utilisez `apply --dry-run` : le control plane vérifie le fichier avec les plugins qu'il a
installés.

Dans un pipeline, `validate` à chaque changement et `apply` une fois la fusion faite suffisent. Une commande qui échoue finit avec un code
différent de zéro, et dit ce qui ne va pas :

```text
the configuration is not valid:
route/orders: service: service "orderz" does not exist
```
