---
title: "FAQ : licence, base de données, MCP"
description: "Questions fréquentes sur Soaig : état du projet, licence, base de données, MCP, langages des plugins."
---

# FAQ

??? question "Puis-je utiliser Soaig en production ?"
    Pas avant la version 1.0. D'ici là, les versions servent à l'essayer et à nous dire ce qui manque. La [feuille de route](roadmap.md) montre ce qui arrive en
    premier.

??? question "Tout est vraiment open source ?"
    Oui. La gateway, le control plane, le portail d'admin et les plugins officiels sont sous licence Apache
    2.0. Il n'y a pas d'édition payante avec des fonctions réservées.

??? question "Soaig est-il construit sur une autre gateway ?"
    Non. Soaig a son propre code. Il tourne sur OpenResty, qui réunit NGINX et Lua, et a fait ses preuves sous de fortes charges.

??? question "Faut-il une base de données ?"
    Pas pour servir les requêtes : les gateways n'en ont pas. PostgreSQL ne sert qu'au control plane, et le
    mode autonome se passe des deux.

??? question "Quelles licences Soaig apporte-t-il avec lui ?"
    Soaig est sous licence Apache 2.0. Ce que contiennent ses programmes n'a que des licences permissives, listées dans
    [`THIRD_PARTY.md`](https://github.com/soaig-org/soaig-core/blob/main/THIRD_PARTY.md) avec les paquets des images. Les textes sont dans
    les images, dans `/usr/share/licenses/soaig`.

??? question "Suis-je obligé d'utiliser la partie IA ?"
    Non. C'est un ensemble de plugins. Si vous ne les activez pas, Soaig est une simple gateway API.

??? question "Que veut dire minimaliste pour Soaig ?"
    Un petit cœur, et des plugins éteints tant que vous n'en avez pas besoin. Une fonction qui peut être un plugin n'entre pas dans
    le cœur. Voyez [Léger par choix](architecture.md#leger-par-choix).

??? question "Pourquoi Lua pour les plugins ?"
    Lua s'exécute dans NGINX, sans appel à un autre processus à chaque requête. D'autres langages sont
    prévus après la v1.0 grâce à une exécution externe, pour les plugins plus lourds.

??? question "Où poser une question ?"
    Sur [Discord](https://discord.gg/WNWESv4jex). Pour un bug, ouvrez une
    [issue](https://github.com/soaig-org/soaig-core/issues).

??? question "Que veut dire Soaig ?"
    « So AI Gateway » : **So**, **AI**, **G**ateway.

??? question "Quelle est la mascotte de Soaig ?"
    Un ouistiti : l'un des plus petits singes, léger et rapide.
