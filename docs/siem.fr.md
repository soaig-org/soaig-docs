---
title: "Envoyer les événements de sécurité à votre SOC"
description: "Donnez les attaques, les accès refusés, les connexions et les changements de Soaig au SIEM de votre équipe sécurité, au format OCSF."
---

# Événements de sécurité pour un SOC

Une équipe sécurité surveille tout dans un seul produit, son SIEM. Soaig ne le remplace pas : il lui envoie ce qui se passe, en
[OCSF](https://ocsf.io), un format commun à plusieurs produits. Deux parties de Soaig envoient, chacune de son côté, et les deux sont
éteintes par défaut.

| Qui envoie | Quoi | Activé par |
| --- | --- | --- |
| Les gateways | Les attaques et les accès refusés | Le plugin `siem` |
| Le control plane | Les connexions, les changements et les [problèmes](monitoring.md) | `SOAIG_SIEM_URL` |

## Depuis les gateways

```yaml
plugins:
  - name: siem
    plugin: siem
    config:
      url: https://splunk.example.com:8088/services/collector/event
      format: splunk
      secret: splunk
```

L'adresse et le secret sont ceux des guides pour [Splunk](splunk.md) et [Datadog](datadog.md). Pour un autre produit, n'écrivez pas
`format` : tout serveur qui accepte un tableau JSON convient. Le token va alors dans l'en-tête `Authorization`, après `Bearer`.
`header_name` et `scheme` changent cela.

`events` choisit ce qui part, et prend les trois premiers par défaut :

| Valeur | Requêtes |
| --- | --- |
| `attack` | Ce que [`waf`](plugins/security.md#waf) a trouvé suspect, refusé ou non |
| `unauthorized` | Refusées par la gateway avec le statut 401, par exemple pour une mauvaise clé |
| `forbidden` | Refusées par la gateway avec le statut 403, par exemple par [`acl`](plugins/access.md#acl) |
| `banned` | Refusées par [`ban`](plugins/security.md#ban) |
| `over_limit` | Refusées par [`rate-limiting`](plugins/traffic.md#rate-limiting) ou [`connection-limiting`](plugins/traffic.md#connection-limiting) |
| `under_attack` | Refusées par [`under-attack`](plugins/security.md#under-attack) |

Les trois derniers peuvent être très nombreux pendant une inondation. Un 401 ou un 403 de votre API n'est pas envoyé, ni une requête
qui ne correspond à aucune route.

## Depuis le control plane

| Variable | Valeur |
| --- | --- |
| `SOAIG_SIEM_URL` | Adresse qui reçoit les événements. Active aussi la [surveillance](monitoring.md) |
| `SOAIG_SIEM_FORMAT` | `json`, par défaut, `splunk` ou `datadog` |
| `SOAIG_SIEM_TOKEN` | Token du destinataire |
| `SOAIG_SIEM_HEADER_NAME`, `SOAIG_SIEM_SCHEME` | En-tête du token et mot placé avant lui, quand ceux du format ne conviennent pas |

Il envoie qui se connecte et qui échoue, qui change quoi, et les problèmes quand ils commencent et quand ils finissent. Ce qui s'est
passé avant le premier démarrage avec cette adresse n'est pas envoyé.

## Ce que reçoit votre équipe

| Classe d'OCSF 1.4.0 | Événements |
| --- | --- |
| HTTP Activity, 4002 | Attaques et accès refusés |
| Authentication, 3002 | Connexions au portail |
| Entity Management, 3004 | Changements de la configuration, des utilisateurs et de leurs droits |
| Detection Finding, 2004 | Problèmes |

`metadata.event_code` dit en un mot ce qu'est l'événement. Dans Splunk, le sourcetype est `ocsf:soaig`. Dans Datadog, les champs sont
sous `ocsf`.

**Ce qui ne part jamais** : les corps, les en-têtes, les paramètres et les clés des requêtes, et le contenu d'un changement. Le nom que
quelqu'un a tapé pour se connecter ne part que si un utilisateur le porte.

## Avec beaucoup de trafic

Chaque worker envoie un lot à la fois, et attend la réponse. Ce qu'il peut envoyer en une seconde est la taille d'un lot divisée par
le temps d'une réponse : avec des lots de 200 événements, par défaut, et un produit qui répond en 100 ms, 2 000 événements. Ce qui
arrive plus vite attend, puis est perdu : les requêtes n'attendent jamais.

Un produit distant, comme un cloud, répond lentement. Si `soaig_queue_dropped_total` augmente, envoyez des lots plus grands, dans
`siem` et dans [`http-log`](plugins/observability.md#http-log) :

```yaml
batch_size: 1000
```

Le produit doit accepter un corps de 1 ou 2 Mo. Datadog prend 1 000 entrées au maximum.

## Quand le SIEM est en panne

- **Les gateways** gardent jusqu'à 10 000 événements par worker, en mémoire, pendant cinq minutes. Elles comptent ce qu'elles perdent
  dans `soaig_queue_dropped_total{plugin="siem"}` : mettez une alerte dessus.
- **Le control plane** garde ses événements dans la base pendant sept jours, et les envoie quand le SIEM revient. Les connexions
  échouées sont en mémoire, 1 000 au plus. Un événement peut arriver deux fois, avec le même `metadata.uid`.

Un SIEM qui refuse un événement du control plane bloque les suivants : ses journaux le disent.

!!! note "Ce qui a été essayé"
    Les événements ont été comparés au schéma d'OCSF 1.4.0, et retrouvés dans Splunk Enterprise 10.9.0. Ils n'ont pas encore été
    essayés avec Splunk Enterprise Security, Elastic ou un compte Datadog.
