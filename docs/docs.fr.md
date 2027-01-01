---
title: "Documentation de l'API Gateway"
description: "Documentation de Soaig : par où commencer, le vocabulaire de la gateway et la liste des pages."
---

# Documentation

La documentation grandit avec le code : elle décrit ce qui marche dans la dernière version, et le dit
quand une fonction est seulement prévue.

## Par où commencer

- Lancer Soaig en quelques minutes : [Démarrage rapide](getting-started.md)
- Utiliser l'interface web : [Portail d'administration](portal.md)
- Décrire vos API dans un fichier, et utiliser la ligne de commande : [Services et routes](configuration.md)
- Changer la configuration depuis un script : [Admin API](admin-api.md)
- Voir les éléments de Soaig sur un schéma, et leur fonctionnement : [Architecture](architecture.md)
- Ouvrir une API aux agents IA : [AI Gateway et MCP](ai-gateway.md)
- L'utiliser dans un chat : [Connecter ChatGPT, Claude et Gemini](connect-ai-apps.md)
- Choisir où placer le control plane : [Déploiement](deployment.md)
- Servir les objets `Ingress` d'un cluster : [Ingress Kubernetes](kubernetes-ingress.md)
- Régler les contrôles de santé, HTTPS et les quotas partagés : [Exploiter Soaig](operations.md)
- Chiffrer le trafic vers vos API, sans gérer de certificats : [Certificats internes](internal-certificates.md)
- Trouver une variable des conteneurs : [Réglages](settings.md)
- Résister à un flot de requêtes : [Attaques DDoS](ddos.md)
- Savoir ce qui ne va pas, par une alerte ou par votre agent IA : [Surveillance](monitoring.md)
- Estimer les serveurs pour votre trafic : [Dimensionner votre infrastructure](sizing.md)
- Régler ou écrire un plugin : [Plugins](plugins.md)
- Décider si Soaig convient à votre politique de sécurité : [Pour les RSSI](ciso.md)
- Voir ce que chaque version doit réussir : [Qualité industrielle](quality.md)
- Participer : [Contribuer](contributing.md)

## Vocabulaire

| Terme | Sens |
| --- | --- |
| Gateway, ou data plane | Reçoit les requêtes de vos clients et les transmet à vos API |
| Control plane | Garde la configuration, sert l'Admin API et le portail, alimente les gateways |
| Service | Une de vos API, avec son adresse |
| Route | La règle qui envoie une requête vers un service : hôte, chemin, méthode |
| Consumer | Un client de vos API : une application, un partenaire, un agent |
| Plugin | Une règle appliquée aux requêtes, rattachée à un workspace, un service, une route ou un consumer |
| Snapshot | Une configuration complète et versionnée, envoyée aux gateways |
