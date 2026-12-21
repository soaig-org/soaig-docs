---
title: "Soaig : l'AI Gateway native et minimaliste"
description: "Soaig est une AI Gateway open source et minimaliste : vos API, serveurs MCP et fournisseurs de LLM derrière une seule porte, avec les mêmes règles."
hide: [navigation, toc]
---

<div class="soaig-hero" markdown>

![Soaig, le ouistiti](assets/soaig-logo.svg#only-light){ width="150" height="150" }
![Soaig, le ouistiti](assets/soaig-logo-dark.svg#only-dark){ width="150" height="150" }

**So** **AI** **G**ateway
{ .soaig-meaning }

# L'AI Gateway native et minimaliste

Vos API, serveurs MCP et fournisseurs de LLM derrière une seule porte, avec les mêmes règles
pour les personnes, les services et les agents. Open source.

[Démarrer](getting-started.md){ .md-button .md-button--primary }
[Voir la feuille de route](roadmap.md){ .md-button }

</div>

<!-- project-stats -->

!!! info "L'API Gateway d'abord, l'IA ensuite"
    Soaig est en début de développement et aucune version n'est encore publiée. Le projet commence par
    une API Gateway qui tient ses promesses. Les fonctions MCP et LLM viennent après, voir la
    [feuille de route](roadmap.md).

<div class="soaig-flow" markdown>
<div class="soaig-flow__box" markdown>
**Clients**
Applications, partenaires, agents IA
</div>
<div class="soaig-flow__arrow" aria-hidden="true">→</div>
<div class="soaig-flow__box soaig-flow__box--gateway" markdown>
**Soaig**
Authentification, quotas, routage, journaux
</div>
<div class="soaig-flow__arrow" aria-hidden="true">→</div>
<div class="soaig-flow__box" markdown>
**Vos services**
API REST, serveurs MCP, fournisseurs de LLM
</div>
</div>

<div class="grid cards" markdown>

-   **Native**

    MCP et les LLM seront gérés par la gateway elle-même, avec l'authentification, les quotas et les
    journaux de vos API.

    [AI Gateway et MCP](ai-gateway.md)

-   **Minimaliste**

    Un ouistiti, pas un gorille. Un conteneur et un fichier suffisent pour démarrer. Le reste est un
    plugin que vous choisissez d'activer.

    [Architecture](architecture.md)

-   **Open source**

    Gateway, control plane, portail et plugins officiels sous licence Apache 2.0. Aucune fonction
    réservée à une édition payante.

    [Contribuer](contributing.md)

</div>
