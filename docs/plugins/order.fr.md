---
title: "Ordre des plugins et niveaux"
description: "Quel plugin de Soaig passe en premier, et quel réglage l'emporte quand un workspace, un service, une route et un consumer règlent le même plugin."
---

# Ordre des plugins

Deux questions reviennent souvent : quel plugin passe en premier, et quel réglage l'emporte quand plusieurs niveaux ont le même
plugin. Le type du plugin répond à la première, le niveau répond à la seconde.

## Lequel passe en premier

Le niveau ne change pas l'ordre. Tous les plugins d'une requête sont dans une seule file, rangés selon leur type : un plugin s'exécute
au même moment, que vous le rattachiez au service, à la route ou au consumer.

| Ordre | Plugin | Pourquoi ici |
| --- | --- | --- |
| 1 | `correlation-id`, puis `opentelemetry` | Suivent chaque requête, même refusée |
| 2 | `cors` | Répond aux navigateurs, qui demandent sans clé |
| 3 | `ban`, `connection-limiting`, `ip-restriction`, puis `geoip` | Refusent une adresse ou un pays avant tout autre travail |
| 4 | `scheduler`, `csp`, puis `redirect` | Ferment l'API à ses heures, reçoivent les rapports des navigateurs, ou envoient le client ailleurs, avant de regarder sa clé |
| 5 | `jwt`, `oidc`, `key-auth`, puis `webhook-signature` | Trouvent qui appelle : le consumer est connu à partir d'ici |
| 6 | `acl`, puis `under-attack` | Vérifient les droits du consumer, puis limitent les clients inconnus |
| 7 | `request-size-limiting`, puis `rate-limiting` | Refusent ce qui est trop gros, puis ce qui vient trop souvent |
| 8 | `waf` | Inspecte ce qui reste, car c'est lui qui coûte le plus |
| 9 | `tool-acl`, `mcp`, puis `request-validator` | Vérifient le droit à l'outil, transforment son appel en requête, puis comparent la requête au document OpenAPI |
| 10 | `request-transformer` | Modifie la requête |
| 11 | `secret-mask`, `llm-proxy`, `agent-guard`, `llm-cache`, `semantic-cache`, puis `token-budget` | Masquent ce qu'un modèle ne doit pas lire, préparent l'appel à un modèle, et vérifient son budget |
| 12 | `response-transformer` | Modifie les en-têtes de la réponse, au retour |
| 13 | `response-cache` | Redonne une réponse déjà connue, une fois tous les contrôles passés |
| 14 | `data-mapper` | Change le JSON, de la requête et de la réponse |
| 15 | `upstream-auth` | Ajoute le compte du service, juste avant l'appel |
| 16 | `mock` | Répond à la place de votre API |
| 17 | `fluent-bit`, `http-log`, `siem`, `prometheus`, puis `pricing` | Enregistrent la requête une fois finie |
| 18 | `compression` | Compresse la réponse que tous les autres ont lue ou changée |

Un plugin qui refuse une requête arrête la file : les suivants ne la contrôlent pas, mais ceux qui enregistrent la voient quand même.
C'est aussi pourquoi un réglage de consumer ne peut changer que ce qui vient après l'authentification : avant elle, la gateway ne sait
pas qui appelle.

## Changer l'ordre

Cet ordre convient à la plupart des API. Depuis la version 0.5.0, vous pouvez donner une autre place à un plugin, avec une `priority` de 1 à
10000 : la plus haute passe en premier. `GET /v1/plugins` donne le nombre habituel de chacun, comme 998 pour `key-auth` et 900
pour `rate-limiting`. Dans le portail, glissez le plugin dans l'onglet **Plugins** d'une route, d'un service ou d'un workspace. Le champ **Priorité** vide de son formulaire montre ce nombre.

Ce quota passe avant l'authentification. Il ralentit aussi ceux qui essaient des clés au hasard :

```yaml
plugins:
  - name: attempts
    plugin: rate-limiting
    route: orders
    priority: 1100
    config: { by: ip, limits: [{ window: minute, limit: 60 }] }
```

!!! warning "Ce qui passe avant l'authentification ne connaît pas le consumer"
    Un quota par consumer compte alors par adresse, et les réglages d'un consumer ne s'appliquent pas. Le portail vous prévient. Pour
    la même raison, un plugin réglé sur un consumer n'a pas de `priority`.

La `priority` appartient au réglage qui s'applique : quand une route règle de nouveau le plugin sans en donner, il reprend sa place
habituelle.

## Quand plusieurs niveaux règlent le même plugin

Un seul réglage s'applique à une requête, le plus précis. Les limites ne s'additionnent pas. Du premier choix au dernier :

1. le consumer, sur cette route
2. le consumer, sur ce service
3. le consumer, partout
4. la route
5. le service
6. le workspace

Avec `rate-limiting` à trois niveaux :

```yaml
plugins:
  - name: everyone
    plugin: rate-limiting
    service: orders
    config: { limits: [{ window: minute, limit: 100 }] }
  - name: export
    plugin: rate-limiting
    route: export
    config: { limits: [{ window: minute, limit: 10 }] }
  - name: mobile
    plugin: rate-limiting
    consumer: mobile
    config: { limits: [{ window: minute, limit: 1000 }] }
```

| Qui appelle | Une route d'`orders` | La route `export` |
| --- | --- | --- |
| `mobile` | 1 000 par minute | 1 000 par minute : son propre réglage l'emporte sur celui de la route |
| Tout autre consumer | 100 par minute | 10 par minute |

Deux plugins différents ne se remplacent jamais : ils s'exécutent tous les deux.
