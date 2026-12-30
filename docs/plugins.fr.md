---
title: "Plugins : JWT, quotas, CORS, OpenTelemetry"
description: "Les plugins officiels de Soaig et leurs réglages, comment ils s'appliquent à une requête et comment écrire les vôtres en Lua."
---

# Plugins

Authentification, quotas, métriques : chaque règle de Soaig est un plugin. Vous activez ceux dont vous avez
besoin, et les autres ne s'exécutent pas : c'est ainsi que Soaig [reste léger](architecture.md#leger-par-choix).

<!-- diagram: request -->

Quatorze sont dans l'image de la gateway. Un administrateur [installe les autres](marketplace.md#installer-un-plugin) depuis la
marketplace, sur toutes les gateways à la fois. Choisissez-en un pour lire ce qu'il fait, où le trouver, un exemple et tous ses réglages.

## Accès

Reconnaître vos clients, puis décider de ce qu'ils peuvent utiliser. [Les réglages de ces plugins](plugins/access.md).

<!-- plugins: access -->

## Sécurité

Arrêter les adresses et les pays indésirables, les attaques, et ceux qui insistent. Fermer une API à certaines heures. [Les réglages de ces plugins](plugins/security.md).

<!-- plugins: security -->

## Trafic

Poser des quotas et des limites, répondre aux navigateurs, garder des réponses en mémoire et donner un prix à chaque appel. [Les réglages de ces plugins](plugins/traffic.md).

<!-- plugins: traffic -->

## Transformation

Changer les en-têtes, les paramètres et le JSON, sans modifier votre API. [Les réglages de ces plugins](plugins/transformation.md).

<!-- plugins: transformation -->

## IA

Ouvrir vos API aux agents, et maîtriser ce que coûtent vos modèles. [Les réglages de ces plugins](plugins/ai.md).

<!-- plugins: ai -->

## Observabilité

Mesurer, tracer et enregistrer les requêtes. [Les réglages de ces plugins](plugins/observability.md).

<!-- plugins: observability -->

Chaque plugin est sous licence Apache 2.0. Certains utilisent des composants d'autres projets : voir les [licences des plugins](plugins/licenses.md).

## À venir

| Plugin | Prévu pour |
| --- | --- |
| Bascule de trafic | v1.0 |
| [Proxy MCP, vos propres MCP Apps](ai-gateway.md) | Prévu |

## Où s'applique un plugin

Un plugin se rattache à tout un workspace, à un service, à une route ou à un consumer. Un consumer peut se
combiner avec un service ou une route. La page de chaque plugin dit où il s'applique.

Quand plusieurs niveaux ont le même plugin, le plus précis l'emporte : voyez [Ordre des plugins](plugins/order.md).

## Écrire un plugin

Un plugin est un dossier de quatre fichiers. Partez de
[soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template).

| Fichier | Rôle |
| --- | --- |
| `handler.lua` | Le code, qui n'utilise que le module `soaig` |
| `schema.json` | Le JSON Schema de ses réglages, vérifié par l'Admin API et la ligne de commande |
| `plugin.yaml` | Nom, version, `author` et `summary` (facultatifs, montrés dans le portail), phases, priorité, rattachements possibles, `protocols` (`http` seul par défaut, ajoutez `grpc` s'il n'a pas besoin du corps), versions de Soaig compatibles |
| `logo.svg` | Son logo, facultatif : une image SVG de 16 Kio au plus, qui contient tout ce qu'elle dessine |

Le portail présente le plugin avec deux autres champs de `plugin.yaml`, à partir de la version 0.12.0. Ils sont facultatifs, et une version plus
ancienne les ignore.

| Champ | Contenu |
| --- | --- |
| `description` | À qui il sert et ce qu'il faut savoir avant de l'utiliser, en 1000 caractères au plus |
| `issues` | L'adresse où signaler un problème. Elle commence par `https://` |

Pour l'essayer, [envoyez-le depuis le portail](marketplace.md#essayer-votre-propre-plugin). Pour le mettre plutôt sur les machines,
placez-le dans `/etc/soaig/plugins/<nom>` et autorisez-le sur la gateway avec
`SOAIG_PLUGINS=bundled,installed,<nom>` : `bundled` pour les plugins de l'image, `installed` pour ceux de la
[marketplace](marketplace.md). Donnez au control plane un dossier avec les mêmes plugins dans `SOAIG_PLUGINS_DIR` : il contrôle leurs
réglages.

Un plugin de ce dossier remplace celui de l'image qui porte le même nom, à partir de la version 0.6.0. Il garde alors sa version quand vous
mettez l'image à jour : mettez-le à jour aussi.

!!! warning "Un plugin est du code de confiance"
    Les plugins s'exécutent dans le processus de la gateway. Ne chargez que des plugins que vous avez relus
    ou dont vous connaissez l'auteur.
