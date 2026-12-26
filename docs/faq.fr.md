---
title: "FAQ : AI Gateway, MCP, WAF, licence"
description: "Qu'est-ce que Soaig, une AI Gateway, quels fournisseurs de LLM, MCP, WAF, Kubernetes, licence et production : les questions fréquentes."
---

# FAQ

??? question "Qu'est-ce que Soaig ?"
    Une gateway open source que vous hébergez vous-même. Elle se place devant vos API, et leur apporte authentification, quotas,
    métriques et pare-feu. La même gateway ouvre vos API aux agents IA en MCP, et appelle vos fournisseurs de LLM. Voyez les
    [fonctionnalités](features.md).

??? question "Qu'est-ce qu'une AI Gateway ?"
    Une gateway entre vos applications, vos agents et les modèles d'IA. Elle garde les clés des fournisseurs, compte les tokens et
    refuse au-delà d'un budget. Elle décide aussi quelles API un agent peut appeler. Dans Soaig, c'est [une famille de
    plugins](ai-gateway.md) de l'API Gateway, avec les mêmes clés et les mêmes quotas.

??? question "Quels fournisseurs de LLM Soaig prend-il en charge ?"
    Il connaît OpenAI, Anthropic, Mistral, Gemini et Ollama. Vous pouvez aussi [désigner un autre serveur](ai-gateway.md#ce-que-soaig-cree-pour-vous).
    Vos applications gardent le SDK du fournisseur : seules l'adresse et la clé changent.

??? question "Comment transformer une API REST en serveur MCP ?"
    Donnez son document OpenAPI 3 à Soaig, dans le portail ou avec `soaigctl`. Chaque opération que vous choisissez devient un outil MCP,
    sans modifier votre API. Voyez [Exposer une API en un clic](ai-gateway.md#exposer-une-api-en-un-clic).

??? question "Soaig a-t-il un pare-feu applicatif (WAF) ?"
    Oui. Le plugin [`waf`](waf.md) applique les règles de l'OWASP dans la gateway. Il détecte d'abord les attaques, puis
    les bloque quand vous le décidez.

??? question "Soaig fonctionne-t-il sur Kubernetes ?"
    Oui, avec un [chart Helm](deployment.md#installer-le-chart). Sa prochaine version servira les [objets `Ingress`](kubernetes-ingress.md) du cluster. Il fonctionne aussi avec Docker, à partir d'[un conteneur et d'un
    fichier](getting-started.md#sans-control-plane).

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
