---
title: "Pourquoi une API Gateway ? Pour DSI et développeurs"
description: "Les problèmes que Soaig résout, pour la personne qui dirige le système d'information et pour celle qui écrit les API, et quand s'en passer."
---

# Pourquoi Soaig ?

Votre entreprise a de plus en plus d'API, de plus en plus de monde pour les appeler, et maintenant des agents et des modèles d'IA.
Chaque projet les protège à sa façon. Soaig met une seule porte devant toutes, avec les mêmes règles pour tout le monde.

[Je dirige le SI](#vous-dirigez-le-si){ .md-button .md-button--primary }
[J'écris les API](#vous-ecrivez-les-api){ .md-button }

## Vous dirigez le SI

| Votre question | Sans gateway | Avec Soaig |
| --- | --- | --- |
| Qui peut appeler nos API ? | Chaque projet a ses clés et ses règles | Un seul endroit pour les [identités, les droits et les quotas](plugins/access.md) |
| Qui arrête les attaques ? | Chaque application se défend seule | Un [pare-feu applicatif](waf.md) devant toutes, avec les règles de l'OWASP |
| Qui a changé cette règle ? | Vous cherchez dans le code de dix projets | Un [journal d'audit](admin-api.md#utilisateurs-et-roles) dit qui, quand, et ce qu'il y avait avant |
| Combien d'IA consommons-nous ? | Vous le découvrez sur la facture | Un [montant de tokens](plugins/ai.md#token-budget) pour chaque client, par jour ou par mois, et un refus au-delà |
| Où sont les clés des fournisseurs d'IA ? | Dans le code et sur les ordinateurs portables | Dans un [fichier de la gateway](ai-gateway.md#llm-gateway) : les équipes utilisent une clé Soaig |
| Que se passe-t-il si l'administration s'arrête ? | Cela dépend de l'outil | Les gateways [continuent de servir](architecture.md#configuration-sans-interruption) leur dernière configuration |

### Garder la main sans freiner les projets

Un seul control plane peut servir toute l'entreprise. Chaque projet a son [workspace](portal.md#workspaces), ne change que ses
propres API, et peut avoir [ses propres gateways](deployment.md#separer-les-projets). Chacun se connecte avec
[le compte de l'entreprise](admin-api.md#authentification-unique).

### Rester indépendant

- Soaig est sous licence Apache 2.0, sans édition payante ni fonction réservée.
- Il tourne sur vos serveurs ou dans votre cloud. Le trafic ne passe pas par nous.
- Il parle des standards ouverts, et les [autres outils sont optionnels](integrations.md).
- La configuration est un fichier lisible, que vous pouvez sortir à tout moment.

## Vous écrivez les API

### Ce que vous n'écrivez plus

- Le contrôle des clés et des [jetons](plugins/access.md#jwt), et les refus qui vont avec.
- Les [quotas](plugins/traffic.md#rate-limiting), et le compte entre plusieurs serveurs.
- Les [en-têtes pour les navigateurs](plugins/traffic.md#cors), les journaux d'accès, les [métriques](plugins/observability.md#prometheus) et les
  [traces](plugins/observability.md#opentelemetry).
- Les nouveaux essais et les [contrôles de santé](operations.md#controles-de-sante) quand un serveur est en panne.

Votre code reçoit les requêtes qui ont passé la porte, et fait ce que lui seul sait faire.

### Comment vous travaillez avec

Ce fichier publie une API, demande une clé et pose un quota :

```yaml
format: soaig/v1

services:
  - { name: orders, host: orders.internal, port: 8080 }

routes:
  - { name: orders, service: orders, paths: [/orders] }

plugins:
  - { name: clients, plugin: key-auth, service: orders }
  - name: quota
    plugin: rate-limiting
    service: orders
    config: { limits: [{ window: minute, limit: 100 }] }
```

Il vit dans Git, à côté de votre code. `soaigctl` le vérifie, montre ce qui va changer, puis l'applique en quelques secondes, sans
couper les requêtes en cours. Vous préférez un écran ou un script ? Le [portail](portal.md) et l'[Admin API](admin-api.md) font la
même chose.

- **Sur votre ordinateur** : [quelques commandes](getting-started.md) lancent tout avec Docker.
- **Pour les agents IA** : votre API devient un ensemble d'[outils MCP](ai-gateway.md#exposer-une-api-en-un-clic), sans la réécrire.
- **Pour une règle à vous** : écrivez un [plugin en Lua](plugins.md#ecrire-un-plugin).

Vous hésitez encore ? Regardez [Soaig à côté des autres gateways](comparison.md).

## Quand vous n'en avez pas besoin

- Vous avez une seule API, appelée par une seule application que vous écrivez aussi. Une bibliothèque dans votre code suffit.
- Il vous faut une gateway en production aujourd'hui. La version 0.11 est là pour essayer : la [feuille de route](roadmap.md) dit ce qui
  manque avant la 1.0.
- Vous voulez que quelqu'un d'autre s'en occupe pour vous. Soaig n'est pas vendu comme un service.

Une gateway ajoute aussi une étape à chaque requête, et un programme de plus à faire tourner. Nous avons
[mesuré la première](performance.md), et gardé le second [léger par choix](architecture.md#leger-par-choix).

[Essayer Soaig](getting-started.md){ .md-button .md-button--primary }
