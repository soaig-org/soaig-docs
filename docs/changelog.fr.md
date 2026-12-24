---
title: "Changelog : les nouveautés de chaque version"
description: "Chaque version de Soaig, la gateway API et IA open source, avec sa date et ce qu'elle améliore : plugins, protection, portail et corrections."
---

# Changelog

Ce qu'apporte chaque version de Soaig, la plus récente en premier. Avant de mettre à jour, lisez
[ce qu'il faut vérifier](operations.md#mettre-a-jour). Pour connaître la suite, voyez la [feuille de route](roadmap.md).

## 0.5.0

*24 décembre 2026.* Un seul plugin fait de Soaig la gateway de vos modèles d'IA. Elle arrête aussi les flots de requêtes et les attaques
répétées, et dit ce que coûte chaque appel.

**Nouveau**

- **Modèles d'IA** : [`llm-proxy`](plugins/ai.md#llm-proxy) apporte ses propres chemins, et un autre fournisseur répond quand le premier
  échoue. [`llm-cache`](plugins/ai.md#llm-cache) redonne une réponse sans la payer deux fois.
- **Protection** : les [bannissements](plugins/security.md#ban), une [limite des requêtes en
  cours](plugins/traffic.md#connection-limiting) et les [pays](plugins/security.md#geoip).
- **Trafic** : [JSON transformé par des filtres jq](plugins/transformation.md#data-mapper), [réponses gardées en
  mémoire](plugins/traffic.md#response-cache), [comptes d'un SaaS](plugins/access.md#upstream-auth) et [un prix par
  appel](plugins/traffic.md#pricing).
- **Administration** : un interrupteur pour chaque service et chaque route, l'[ordre des plugins](plugins/order.md), et les [plugins de
  chaque workspace](admin-api.md#choisir-les-plugins-dun-workspace).
- **Surveillance** : Soaig [trouve les problèmes](monitoring.md) et vous les signale par e-mail, dans Prometheus ou par votre agent IA.

**Plus rapide**

- Le [WAF](performance.md#limpact-du-waf) a un nouveau moteur, en Rust, qui ne démarre que si une route l'utilise.
- L'image de la gateway est [environ deux fois plus petite](architecture.md#leger-par-choix).

**Corrigé**

- Les plugins qui envoient les journaux et les traces ne perdent plus d'entrées à fort trafic, ou quand leur destinataire s'absente quelques
  secondes.

[Toutes les notes de la 0.5.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.5.0)

## 0.4.0

*23 décembre 2026.* La gateway arrête les attaques avant qu'elles n'atteignent vos API, et relaie les services gRPC.

**Nouveau**

- **Pare-feu applicatif** : le plugin [`waf`](plugins/security.md#waf) détecte les attaques avec les règles de l'OWASP, puis les bloque
  quand vous le décidez. Le portail montre [ce qu'il trouve](portal.md#lire-ce-que-trouve-le-waf).
- **[Services gRPC](operations.md#services-grpc)**, flux compris.
- **[Hôtes réservés à un workspace](admin-api.md#reserver-des-hotes-a-un-workspace)** : une autre équipe ne peut pas les prendre.
- **Gateways à surveiller** : le portail et Prometheus montrent celles qui sont en retard d'une version, et [celles qui sont
  pleines](operations.md#surveiller-la-charge).
- **Portail** : un résumé des workspaces, et un éditeur de leur YAML qui montre les erreurs.

**Corrigé**

- `X-Forwarded-Port` contient le port que le client a appelé.
- La gateway ne relaie l'en-tête `Upgrade` que pour WebSocket, ce qui la rend plus sûre.

[Toutes les notes de la 0.4.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.4.0)

## 0.3.0

*22 décembre 2026.* Les premières fonctions d'IA arrivent, et un control plane peut servir plusieurs projets.

**Nouveau**

- **[LLM Gateway](ai-gateway.md#llm-gateway)** : des appels à OpenAI, Anthropic ou un service compatible avec une clé qui reste dans la
  gateway, et une quantité de tokens pour chaque consumer.
- **[Vos API comme outils pour les agents IA](ai-gateway.md#exposer-une-api-en-un-clic)**, par MCP, avec des réponses en tableau dans les
  applications de chat compatibles avec les [MCP Apps](ai-gateway.md#mcp-apps).
- **[Clusters](deployment.md#separer-les-projets)** : les gateways d'un projet ne reçoivent que ses workspaces.
- **[Authentification unique](admin-api.md#authentification-unique)** au portail, avec les comptes de votre entreprise.
- **[Délais et nouvelles tentatives](operations.md#delais-et-nouvelles-tentatives)** pour chaque route.
- **Portail** : une carte de l'infrastructure, et une page pour offrir un service aux agents IA.

[Toutes les notes de la 0.3.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.3.0)

## 0.2.0

*22 décembre 2026.* Vous gérez les gateways depuis un portail, et Soaig fonctionne dans Kubernetes.

**Nouveau**

- **[Portail d'administration](portal.md)**, dans l'image du control plane.
- **[Utilisateurs](admin-api.md#utilisateurs-et-roles)**, avec un rôle dans chaque workspace, et un journal d'audit de chaque changement.
- **Plugins** `mock`, pour répondre à la place d'une API, et `fluent-bit`, pour envoyer les journaux à Fluent Bit.
- **[Taille maximale des requêtes](operations.md#taille-maximale-des-requetes)** pour chaque service.
- **Kubernetes** identifie ses gateways, sans certificats à distribuer.

**Corrigé**

- Une requête qui nomme deux hôtes est refusée. Cela rend la gateway plus sûre.
- Les quotas partagés par Redis ou Valkey restent exacts quand une requête est refusée, ou quand Redis tombe en panne.

[Toutes les notes de la 0.2.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.2.0)

## 0.1.0

*21 décembre 2026.* La première version : une API Gateway sur OpenResty et Lua, avec un control plane en Go.

**Nouveau**

- **13 plugins** : clés d'API, JWT, groupes, quotas, CORS, transformations, journaux, métriques et traces.
- **[Contrôles de santé](operations.md#controles-de-sante)**, [certificats par hôte](operations.md#https), et quotas partagés par Redis ou
  Valkey.
- **[Admin API](admin-api.md)**, workspaces et fichiers déclaratifs.
- **Des gateways qui continuent de servir** sans control plane ni base de données.

[Toutes les notes de la 0.1.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.1.0)
