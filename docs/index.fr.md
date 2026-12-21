---
title: "Soaig : la gateway API open source qui parle MCP"
description: "Soaig est une gateway API open source bâtie sur NGINX et Lua. Gérez vos API, exposez-les aux agents IA en MCP, gardez le contrôle des deux."
hide: [navigation, toc]
---

<div class="soaig-hero" markdown>

![Soaig, le ouistiti](assets/soaig-logo.svg#only-light){ width="150" height="150" }
![Soaig, le ouistiti](assets/soaig-logo-dark.svg#only-dark){ width="150" height="150" }

**So** **AI** **G**ateway
{ .soaig-meaning }

# La gateway API open source qui parle MCP

Gérez vos API. Ouvrez-les aux agents IA. Gardez le contrôle des deux, avec les mêmes règles
pour les personnes, les services et les agents.

[Démarrer](getting-started.md){ .md-button .md-button--primary }
[Voir la feuille de route](roadmap.md){ .md-button }

</div>

<!-- project-stats -->

!!! info "Soaig est en début de développement"
    Aucune version n'est encore publiée. Ce site décrit ce qui est en construction, et chaque
    page indique dans quelle phase une fonction arrive. La [feuille de route](roadmap.md) est
    publique, et c'est le meilleur moment pour donner votre avis.

## Une seule porte pour tous les clients

Vos API ont déjà une authentification, des quotas et des journaux. Les agents IA doivent passer
par la même porte, pas à côté.

<div class="soaig-flow" markdown>
<div class="soaig-flow__box" markdown>
**Clients**
Applications, partenaires, agents IA
</div>
<div class="soaig-flow__arrow" aria-hidden="true">→</div>
<div class="soaig-flow__box soaig-flow__box--gateway" markdown>
**Soaig**
Authentification, quotas, routage, transformation, journaux, REST vers MCP
</div>
<div class="soaig-flow__arrow" aria-hidden="true">→</div>
<div class="soaig-flow__box" markdown>
**Vos services**
API REST, serveurs MCP, fournisseurs de LLM
</div>
</div>

## Pourquoi Soaig

<div class="grid cards" markdown>

-   :material-feather:{ .lg .middle } **Léger sur le chemin des requêtes**

    ---

    Un ouistiti, pas un gorille. Une requête ne demande que des recherches en mémoire : ni base
    de données, ni appel au control plane.

    [Architecture](architecture.md)

-   :material-robot-outline:{ .lg .middle } **Prêt pour les agents IA**

    ---

    Transformez une API REST en serveur MCP depuis son document OpenAPI, avec des règles d'accès
    pour chaque outil.

    [AI Gateway et MCP](ai-gateway.md)

-   :material-puzzle-outline:{ .lg .middle } **Extensible en Lua**

    ---

    Chaque règle est un plugin, avec le même cycle de vie que ceux que vous écrivez.

    [Plugins](plugins.md)

-   :material-heart-pulse:{ .lg .middle } **La stabilité d'abord**

    ---

    Le processus de publication impose un test d'endurance de 24 heures avant chaque version,
    avec son rapport publié ici.

    [Performance et stabilité](performance.md)

-   :material-api:{ .lg .middle } **L'API d'abord**

    ---

    Tout ce que fait le portail d'admin passe par une API REST documentée, ouverte à vos scripts
    et à Git.

    [Fonctionnalités](features.md)

-   :material-source-branch:{ .lg .middle } **Entièrement open source**

    ---

    Gateway, control plane, portail et plugins officiels sous licence Apache 2.0. Aucune fonction
    réservée à une édition payante.

    [Contribuer](contributing.md)

</div>
