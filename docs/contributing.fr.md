---
title: "Contribuer à une API Gateway open source"
description: "Contribuer à Soaig : dépôts, idées, code, documentation et traductions."
---

# Contribuer

Soaig démarre, et un avis donné aujourd'hui pèse plus qu'un correctif dans un an.

## Les dépôts

| Dépôt | Contenu |
| --- | --- |
| [soaig-core](https://github.com/soaig-org/soaig-core) | Gateway, control plane, ligne de commande, plugins essentiels |
| [soaig-marketplace](https://github.com/soaig-org/soaig-marketplace) | Les autres plugins officiels, et le catalogue |
| [soaig-portal](https://github.com/soaig-org/soaig-portal) | Portail d'admin |
| [soaig-charts](https://github.com/soaig-org/soaig-charts) | Chart Helm |
| [soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template) | Point de départ d'un plugin |
| [soaig-docs](https://github.com/soaig-org/soaig-docs) | Ce site |
| [soaig-demo](https://github.com/soaig-org/soaig-demo) | Démonstration publique, [demo.soaig.org](https://demo.soaig.org) |
| [soaig-bench](https://github.com/soaig-org/soaig-bench) | Tests de performance, et comparaison avec d'autres gateways |

## Votre première contribution

1. Choisissez un sujet : une page à clarifier, un bug, ou une idée à discuter dans une
   [issue](https://github.com/soaig-org/soaig-core/issues) avant d'écrire du code.
2. Faites un fork du dépôt et suivez son README. Pour le code, `./start.sh` dans soaig-core lance tout avec
   Docker et recharge vos changements. `./start.sh test` lance les tests.
3. Ouvrez une pull request sur un seul sujet, qui dit pourquoi le changement est utile. Signez vos commits
   avec `git commit -s`.

Le [guide de contribution](https://github.com/soaig-org/.github/blob/main/CONTRIBUTING.md) donne les détails, en anglais,
et les [décisions d'architecture](https://github.com/soaig-org/soaig-core/blob/main/docs/adr/README.md) expliquent
les choix du projet.

## Comment aider

- **Rejoignez la discussion** : questions, idées et avancement sont sur [Discord](https://discord.gg/WNWESv4jex).
- **Racontez votre cas d'usage** : quelles API, quels agents, quelles contraintes. Ouvrez une
  [issue](https://github.com/soaig-org/soaig-core/issues).
- **Écrivez du code** : les tests font partie de chaque changement, et la [couverture](quality.md#une-couverture-de-test-elevee) a un
  minimum.
- **Améliorez ce site** : le crayon en haut de chaque page l'ouvre sur GitHub.
- **Traduisez** : chaque page est un fichier Markdown par langue. Le
  [README de soaig-docs](https://github.com/soaig-org/soaig-docs#translations) explique comment en ajouter une.
- **Mettez une étoile** à [soaig-core](https://github.com/soaig-org/soaig-core) : elle aide les autres à
  trouver le projet.
