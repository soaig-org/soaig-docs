---
description: "Documentation de Soaig : par où commencer, le vocabulaire de la gateway et la liste des pages."
---

# Documentation

La documentation grandit avec le code. La référence de l'Admin API et des plugins sera publiée ici
avec la première version.

## Par où commencer

- Voir ce qu'il faut pour lancer Soaig : [Démarrer](getting-started.md)
- Comprendre son fonctionnement : [Architecture](architecture.md)
- Ouvrir une API aux agents IA : [AI Gateway et MCP](ai-gateway.md)
- Écrire un plugin : [Plugins](plugins.md)
- Participer : [Contribuer](contributing.md)

## Vocabulaire

| Terme | Sens |
| --- | --- |
| Gateway, ou data plane | Reçoit les requêtes de vos clients et les transmet à vos API |
| Control plane | Garde la configuration, sert l'Admin API et le portail, alimente les gateways |
| Service | Une de vos API, avec son adresse |
| Route | La règle qui envoie une requête vers un service : hôte, chemin, méthode |
| Consumer | Un client de vos API : une application, un partenaire, un agent |
| Plugin | Une règle appliquée aux requêtes, rattachée à un service, une route ou un consumer |
| Snapshot | Une configuration complète et versionnée, envoyée aux gateways |
