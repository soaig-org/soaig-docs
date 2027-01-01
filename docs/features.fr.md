---
title: "Fonctionnalités de l'API Gateway open source"
description: "Ce que Soaig fait aujourd'hui et ce qui vient ensuite : gestion d'API, sécurité, observabilité, portail d'admin et AI Gateway."
---

# Fonctionnalités

**Disponible** veut dire que la fonction marche dans la
[version 0.12.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.12.0). Pour les autres,
la dernière colonne donne l'étape prévue, voir la [feuille de route](roadmap.md).
Disponible ne veut pas dire prêt pour la production : Soaig ne le sera pas avant la version 1.0.

## Gestion des API

| Fonction | Ce qu'elle fait | État |
| --- | --- | --- |
| Services et routes | Routage par hôte, joker, chemin exact ou préfixe, méthode, en-tête, et [HTTP ou HTTPS](configuration.md#quelle-route-prend-une-requete) | Disponible |
| Répartition de charge | Poids, [délais et nouvelles tentatives](operations.md#delais-et-nouvelles-tentatives) par service ou par route, réutilisation des connexions, flux et WebSocket | Disponible |
| gRPC | [Services et méthodes](operations.md#services-grpc), flux dans les deux sens, erreurs au format gRPC | Disponible |
| Configuration à chaud | Une nouvelle configuration s'applique en quelques secondes, sans requête perdue | Disponible |
| Fichiers déclaratifs | YAML gardé dans Git, avec simulation | Disponible |
| Workspaces | Une configuration séparée pour chaque équipe, avec [les plugins que vous autorisez](admin-api.md#choisir-les-plugins-dun-workspace) et [une personne à contacter](portal.md#choisir-qui-contacter) | Disponible |
| Clusters | Des gateways qui ne reçoivent que les [workspaces de leur projet](deployment.md#separer-les-projets) | Disponible |
| Chart Helm | [Installation sur Kubernetes](deployment.md#installer-le-chart), 1.30 ou plus | Disponible |
| Ingress Kubernetes | Les [objets `Ingress`](kubernetes-ingress.md) d'un cluster, avec leurs certificats et les plugins de Soaig. | Disponible |
| Gateway API de Kubernetes | Les [objets `Gateway` et `HTTPRoute`](kubernetes-ingress.md#gateway-api) d'un cluster, dans une première version. Éteinte par défaut | Première version |
| Installation simple | Une gateway [rejoint Soaig avec un jeton](deployment.md#2-lancer-une-gateway), sans certificat à copier, et un lien crée le [premier administrateur](portal.md#se-connecter) | Disponible |
| Mode autonome | Une gateway et un fichier, sans control plane ni base de données | Disponible |
| Contrôles de santé | Une cible en panne ne reçoit plus de trafic avant son rétablissement | Disponible |
| Disjoncteur, services TCP | | Prévu |
| Portail d'admin | [Interface web](portal.md) pour voir le trafic et changer la configuration | Disponible |

## Sécurité et trafic

| Fonction | Ce qu'elle fait | État |
| --- | --- | --- |
| Clés d'API | Plusieurs clés par consumer, avec une date d'expiration. Seul leur hash est gardé | Disponible |
| JWT | Jetons vérifiés avec les clés publiques de leur émetteur | Disponible |
| OpenID Connect | [Jetons vérifiés et personnes connectées](plugins/access.md#oidc) avec votre fournisseur, à partir de sa seule adresse | Disponible |
| Webhooks | Ceux de GitHub, de Stripe et de Slack [contrôlés grâce à leur signature](plugins/access.md#webhook-signature), avant que votre service ne les reçoive | Disponible |
| Restriction d'IP | Adresses autorisées ou refusées | Disponible |
| Pays | Clients [autorisés ou refusés selon leur pays](plugins/security.md#geoip), sans appeler un autre service | Disponible |
| Horaires d'ouverture | Une API [fermée à certaines heures de la semaine](plugins/security.md#scheduler), dans votre fuseau horaire | Disponible |
| Pare-feu applicatif (WAF) | Attaques [détectées, puis bloquées](waf.md), avec les règles de l'OWASP et [les vôtres](plugins/security.md#combiner-plusieurs-conditions) | Disponible |
| Validation des requêtes | Requêtes [comparées au document OpenAPI](plugins/security.md#request-validator) de l'API, et refusées quand elles ne le respectent pas | Disponible |
| Bannissement | Adresses qui attaquent, ou dépassent leurs limites, encore et encore [refusées pour un temps](plugins/security.md#ban), sur l'avis d'AbuseIPDB si vous le voulez | Disponible |
| Sous attaque | Le temps d'une attaque, les clients avec une clé passent et les autres sont [ralentis ou refusés](plugins/security.md#under-attack). Arrêt automatique | Disponible |
| Comptes d'un SaaS | Vos clients utilisent [un service avec un compte](plugins/access.md#upstream-auth) qui reste dans la gateway : token d'API, mot de passe ou OAuth | Disponible |
| Groupes | Routes autorisées ou refusées selon le groupe du consumer | Disponible |
| Rate limiting | Quotas par consumer, adresse, en-tête ou route, sur chaque gateway ou partagés entre elles | Disponible |
| Requêtes en cours | Une [limite par adresse](plugins/traffic.md#connection-limiting), contre les clients qui gardent beaucoup de requêtes ouvertes | Disponible |
| Coûts | Un [prix par appel](plugins/traffic.md#pricing) et pour les [tokens de chaque modèle](plugins/traffic.md#token-prices), et ce que coûte chaque mois par consumer, service et route, avec un export en CSV. Un [budget par API](plugins/traffic.md#cost-budget) ou par [utilisateur](plugins/traffic.md#consumer-budget), qui prévient ou refuse les appels une fois dépensé | Disponible |
| Cache des réponses | Réponses d'un service [redonnées depuis la mémoire](plugins/traffic.md#response-cache), sans mélanger les clients | Disponible |
| Compression | Réponses [plus petites](plugins/traffic.md#compression) avec gzip, Brotli ou Zstandard, selon ce que chaque client accepte | Disponible |
| CORS | Appels depuis un navigateur sur une autre origine | Disponible |
| Taille des requêtes | Un [corps maximal](operations.md#taille-maximale-des-requetes) pour chaque API | Disponible |
| Transformations | En-têtes et paramètres d'URL ajoutés, remplacés ou retirés, et [JSON changé par des filtres jq](plugins/transformation.md#data-mapper) | Disponible |
| Redirections | Clients envoyés vers [un autre schéma, hôte ou port](plugins/traffic.md#redirect), comme HTTPS | Disponible |
| Réponses simulées | Une réponse fixe à la place d'une API qui n'existe pas encore | Disponible |
| HTTPS | Certificats par hôte, en fichiers ou [donnés à un workspace](admin-api.md#donner-un-certificat-a-un-workspace), renouvelés sans redémarrage | Disponible |
| Certificats automatiques (ACME) | Obtenus auprès de [Let's Encrypt](admin-api.md#lets-encrypt) et renouvelés par Soaig | Disponible |
| Certificats internes (ACME) | Signés par Soaig pour les serveurs de vos API, qui [les renouvellent seuls](internal-certificates.md) avec nginx, Caddy ou Certbot | Disponible |
| TLS mutuel (mTLS) | Un certificat [demandé aux clients](operations.md#tls-mutuel-mtls) d'un workspace, ou présenté à une API | Disponible |
| Clé de signature | [Changée pendant que les gateways servent](deployment.md#changer-la-cle-de-signature) : elles apprennent la nouvelle toutes seules | Disponible |
| Utilisateurs, rôles et journal d'audit | [Qui peut lire ou changer chaque workspace](admin-api.md#utilisateurs-et-roles), et qui a changé quoi | Disponible |
| Libre-service | Les personnes des domaines e-mail que vous choisissez [créent leur compte et leur workspace](admin-api.md#laisser-chacun-creer-son-compte). Fermé par défaut | Disponible |
| Hôtes réservés | Un administrateur [choisit les hôtes d'un workspace](admin-api.md#reserver-des-hotes-a-un-workspace), fermés aux autres | Disponible |
| Authentification unique | Le portail s'ouvre avec [les comptes de votre entreprise](admin-api.md#authentification-unique), en OpenID Connect, avec des rôles par groupe | Disponible |
| Double authentification | [Un code après le mot de passe](admin-api.md#double-authentification) dans le portail, donné par une application ou par e-mail. Désactivée par défaut | Disponible |

## Observabilité

| Fonction | Ce qu'elle fait | État |
| --- | --- | --- |
| Prometheus | Métriques par route et par service, avec un tableau de bord Grafana prêt à l'emploi | Disponible |
| Journal d'accès | JSON sur la sortie standard | Disponible |
| État des gateways | Dans le portail et l'[Admin API](admin-api.md) | Disponible |
| Surveillance | [Problèmes trouvés](monitoring.md) par le control plane, pour Prometheus, par e-mail ou pour votre agent IA en MCP. Désactivée par défaut | Disponible |
| Installation de plugins | Un administrateur installe un plugin, ou change sa version, depuis la [marketplace](marketplace.md). Les gateways ne redémarrent pas | Disponible |
| Vos propres plugins | Envoyez [un plugin sous forme de fichier](marketplace.md#essayer-votre-propre-plugin) et choisissez les workspaces qui peuvent l'utiliser. Une gateway le refuse si vous ne l'autorisez pas | Disponible |
| Page de statut | Une [page publique](monitoring.md#publier-une-page-de-statut) pour les clients de vos API : état, disponibilité et incidents. Fermée par défaut | Disponible |
| Carte de l'infrastructure | [Gateways, services et consumers actifs](portal.md#voir-toute-la-plateforme) sur une page du portail | Disponible |
| OpenTelemetry | Traces envoyées à votre collecteur | Disponible |
| Envoi des journaux | Journal d'accès envoyé par lots à une adresse HTTP, à [Splunk](splunk.md) ou à [Datadog](datadog.md), avec toutes les erreurs et seulement une part des succès si vous voulez | Disponible |
| SIEM | Attaques, accès refusés, connexions et changements [envoyés à votre équipe de sécurité](siem.md), au format OCSF | Disponible |
| Échanges complets | Requêtes et réponses, corps compris, envoyées à Fluent Bit | Disponible |

## AI Gateway

| Fonction | Ce qu'elle fait | État |
| --- | --- | --- |
| REST vers MCP | Une API dotée d'un document OpenAPI [devient un serveur MCP](ai-gateway.md#exposer-une-api-en-un-clic) | Disponible |
| Outils par consumer | [`tool-acl`](plugins/ai.md#tool-acl) choisit les outils MCP que chaque consumer voit et appelle | Disponible |
| Proxy MCP | Authentification, quotas et journaux devant des serveurs MCP existants | Prévu |
| MCP Apps | La réponse d'un outil s'ouvre [en tableau ou en fiche](ai-gateway.md#un-tableau-a-la-place-du-json) dans la conversation | Disponible |
| Vos propres MCP Apps | Les interfaces que vous avez écrites s'ouvrent dans la conversation, avec les mêmes contrôles | Prévu |
| LLM Gateway | Des [fournisseurs de modèles](ai-gateway.md#llm-gateway) appelés avec une clé qui reste dans la gateway | Disponible |
| Données sensibles | [`secret-mask`](plugins/ai.md#secret-mask) masque emails, clés et numéros de carte avant qu'un modèle ne les reçoive | Disponible |
| Budgets de tokens | Un montant de tokens de LLM pour chaque consumer, par jour ou par mois, avec [sa consommation](ai-gateway.md#suivre-le-budget-de-chaque-consumer) | Disponible |
| Garde des agents | Les agents qui tournent en boucle, ou dont la session est trop longue, sont arrêtés | Disponible |
| Cache LLM | La réponse à [une requête identique](plugins/ai.md#llm-cache) redonnée, sans appeler le fournisseur | Disponible |
| Cache sémantique pour agents | La réponse finale d'un agent redonnée quand [la même question](plugins/ai.md#semantic-cache) revient avec d'autres mots | Disponible |
| Repli entre LLM | [Un autre fournisseur](ai-gateway.md#quand-un-fournisseur-est-en-panne) quand le premier est en panne, lent ou surchargé | Disponible |

Plus de détails dans [AI Gateway et MCP](ai-gateway.md).
