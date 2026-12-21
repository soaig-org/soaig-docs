---
title: "Gateway MCP et LLM pour agents IA (prévu)"
description: "Prévu après la v1.0 : exposez vos API REST aux agents IA en MCP, encadrez des serveurs MCP et maîtrisez l'usage des fournisseurs de LLM avec Soaig."
---

# AI Gateway et MCP

!!! note "Phase 3 de la [feuille de route](roadmap.md)"
    Cette page décrit la conception. Des détails peuvent changer avant la publication.

L'AI Gateway n'est pas un produit à part. C'est une famille de plugins de la même gateway : votre
authentification, vos quotas et vos journaux s'appliquent donc aussi aux agents.

## Trois façons de servir du MCP

<!-- diagram: mcp -->

| Mode | Ce qu'il fait | Pour |
| --- | --- | --- |
| Conversion | Construit des outils MCP depuis le document OpenAPI d'un service, et traduit chaque appel d'outil en requête REST | Ouvrir une API existante aux agents |
| Agrégation | Regroupe les outils de plusieurs services derrière une adresse | Proposer un catalogue par équipe ou par produit |
| Proxy | Relaie vers un serveur MCP existant en ajoutant vos règles | Encadrer des serveurs MCP tiers |

## Exposer une API en un clic

1. Dans le portail, ouvrez un service doté d'un document OpenAPI et choisissez de l'exposer en MCP.
2. Chaque opération devient un outil. Seules les opérations de lecture sont activées par défaut. Celles
   qui écrivent ou suppriment sont listées, mais c'est à vous de les activer.
3. Vérifiez la liste des outils telle qu'un agent la verra, et essayez-en un.
4. Copiez l'adresse dans votre client MCP.

La même action existe dans l'Admin API, elle peut donc être automatisée.

## Des droits pour chaque outil

Soaig décide qui peut appeler quel outil, par consumer ou par groupe. Les descriptions des outils
tiers sont épinglées : un changement que personne n'a approuvé n'est pas transmis aux agents.

## MCP Apps

[MCP Apps](https://modelcontextprotocol.io/seps/1865-mcp-apps-interactive-user-interfaces-for-mcp) est une extension
officielle de MCP. Un outil peut venir avec une interface, une petite page web que l'application de chat ouvre
dans un bac à sable, au sein de la conversation. L'utilisateur y choisit une date, remplit un formulaire ou lit
un graphique sans en sortir.

<!-- diagram: app -->

Ce que fera Soaig :

- **Transporter les interfaces** : les ressources `ui://` de vos serveurs MCP parviendront aux applications qui les
  prennent en charge.
- **Contrôler chaque action** : un clic qui appelle un outil passera par la même clé, les mêmes droits et le même
  quota qu'un appel de l'agent.

Une application qui ne prend pas en charge MCP Apps reçoit toujours la réponse en texte de l'outil.

## LLM Gateway

<!-- diagram: llm -->

Une seule adresse devant plusieurs fournisseurs de modèles. Vos applications utilisent un jeton Soaig,
et les clés des fournisseurs ne quittent jamais la gateway.

- **Routage** : poids entre modèles, repli vers un autre fournisseur après une erreur ou une limite.
- **Budgets** : un plafond en tokens ou en montant par consumer, groupe ou modèle, avec une alerte avant
  le plafond.
- **Suivi** : coût, tokens, latence et erreurs, par consumer et par modèle.
