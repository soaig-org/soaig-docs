---
title: "Réglages : gateway et control plane"
description: "Toutes les variables d'environnement de la gateway Soaig et de son control plane, avec leur valeur par défaut et la page qui les explique."
---

# Réglages

Les conteneurs lisent ces variables d'environnement au démarrage. Seules quelques-unes sont obligatoires : les autres ont une valeur par
défaut qui convient à la plupart des installations. Ce qui concerne vos API n'est pas ici, mais dans la [configuration](configuration.md).

## Gateway

### D'où vient sa configuration

| Variable | Par défaut | Sens |
| --- | --- | --- |
| `SOAIG_CONTROL_PLANE` | aucun | Adresse du [control plane](deployment.md#control-plane-centralise), comme `control-plane:8005` |
| `SOAIG_CONFIG` | aucun | Un fichier, pour fonctionner [sans control plane](deployment.md#sans-control-plane) |
| `SOAIG_REPORT_PERIOD` | `5s` | Durée entre deux rapports au control plane, de `1s` à `60s`. Plus courte, elle rafraîchit plus vite le [portail](portal.md). Plus longue, elle ménage un réseau lent ou la base d'une grande flotte. Chaque gateway peut avoir la sienne |
| `SOAIG_CLUSTER` | aucun | [Cluster](deployment.md#separer-les-projets) de cette gateway. Son certificat ou son compte de service doit le prouver. Inutile avec un jeton |
| `SOAIG_JOIN_TOKEN` | aucun | [Jeton](deployment.md#2-lancer-une-gateway) qui donne son certificat à la gateway, quand elle n'en a pas |
| `SOAIG_JOIN_TOKEN_FILE` | aucun | Fichier qui contient ce jeton, écrit par le control plane de la même machine |
| `SOAIG_TLS_DIR` | `/etc/soaig/tls` | Dossier de ses certificats pour le control plane, sans jeton |
| `SOAIG_TOKEN_FILE` | aucun | Jeton du pod Kubernetes, à la place d'un certificat. Le chart Helm le règle |

Donnez une des deux premières.

### HTTPS et réseau

| Variable | Par défaut | Sens |
| --- | --- | --- |
| `SOAIG_HTTP_PORT` | `8000` | Port pour HTTP |
| `SOAIG_HTTPS_PORT` | `8443` | Port pour HTTPS |
| `SOAIG_HTTPS` | `on` avec un certificat par défaut, sinon `off` | [Ouvre le port pour HTTPS](operations.md#https) |
| `SOAIG_STATUS_PORT` | `8100` | Port de `/health`, `/ready`, `/status` et `/metrics`. Gardez-le privé |
| `SOAIG_TLS_CERTIFICATE`, `SOAIG_TLS_KEY` | aucun | Fichiers du [certificat par défaut](operations.md#https) |
| `SOAIG_CERTIFICATES_DIR` | aucun | Dossier des [certificats par hôte](operations.md#https) |
| `SOAIG_TLS_MIN_VERSION` | `1.2` | [Plus ancienne version de TLS](operations.md#versions-et-chiffrements-tls) pour les clients |
| `SOAIG_TLS_CIPHERS` | les « intermediate » | [Chiffrements](operations.md#versions-et-chiffrements-tls) que les clients peuvent utiliser |
| `SOAIG_TLS_GROUPS` | les hybrides avec ML-KEM, puis les courbes habituelles | [Groupes de l'échange de clés](operations.md#versions-et-chiffrements-tls) que les clients peuvent utiliser |
| `SOAIG_TRUSTED_PROXIES` | aucun | [Répartiteurs de charge](operations.md#derriere-un-repartiteur-de-charge) dont `X-Forwarded-For` et `X-Forwarded-Proto` sont crus |

### Plugins

| Variable | Par défaut | Sens |
| --- | --- | --- |
| `SOAIG_PLUGINS` | `bundled,installed` | Plugins qui peuvent tourner : ceux de l'image, ceux de la [marketplace](marketplace.md), ceux qu'un administrateur a [envoyés sous forme de fichier](marketplace.md#essayer-votre-propre-plugin) avec `uploaded`, ou des [noms](architecture.md#leger-par-choix) |
| `SOAIG_MARKETPLACE_KEYS` | aucun | Clés publiques d'[autres marketplaces](marketplace.md#utiliser-un-autre-catalogue), séparées par des virgules |
| `SOAIG_SECRETS_DIR` | aucun | Dossier des [clés pour d'autres services](ai-gateway.md#un-premier-modele-derriere-soaig) : `<workspace>/<nom>`. Aussi les certificats du [TLS mutuel](operations.md#tls-mutuel-mtls) |
| `SOAIG_REDIS_URL` | aucun | Redis ou Valkey, pour ce que [plusieurs gateways partagent](operations.md#quotas-partages-entre-gateways) |
| `SOAIG_GEOIP_DATABASE` | celle du plugin installé | Pays des adresses, pour [`geoip`](plugins/security.md#geoip), au format MaxMind DB |
| `SOAIG_CACHE_SIZE` | `64m` | Mémoire des réponses que gardent [`response-cache`](plugins/traffic.md#response-cache), [`llm-cache`](plugins/ai.md#llm-cache) et [`semantic-cache`](plugins/ai.md#semantic-cache) |

### Charge et journaux

| Variable | Par défaut | Sens |
| --- | --- | --- |
| `SOAIG_WORKERS` | `auto` | [Processus de travail](operations.md#surveiller-la-charge), un par CPU. À régler quand le conteneur a une limite de CPU |
| `SOAIG_WORKER_CONNECTIONS` | `16384` | Connexions que chaque worker peut tenir, avec les clients et avec vos API |
| `SOAIG_UPSTREAM_KEEPALIVE` | `1024` | Connexions inactives vers vos API que chaque worker garde |
| `SOAIG_MAX_BODY_SIZE` | `10m` | [Taille maximale d'une requête](operations.md#taille-maximale-des-requetes) pour un service sans limite à lui |
| `SOAIG_BODY_SIZE_CEILING` | `100m` | Plus grande limite qu'un service peut avoir |
| `SOAIG_COUNTERS_SIZE` | `64m` | Mémoire des compteurs, comme ceux des quotas |
| `SOAIG_METRICS_SIZE` | `16m` | Mémoire des [métriques](plugins/observability.md#prometheus) |
| `SOAIG_ACCESS_LOG` | `on` | Journal d'accès en JSON sur la sortie standard. `off` l'arrête |
| `SOAIG_LOG_LEVEL` | `notice` | Messages les moins graves du journal d'erreurs : `debug`, `info`, `notice`, `warn`, `error` ou `crit` |

## Control plane

### Pour démarrer

| Variable | Par défaut | Sens |
| --- | --- | --- |
| `SOAIG_DATABASE_URL` | **obligatoire** | Adresse de PostgreSQL |
| `SOAIG_ADMIN_TOKEN` | aucun | Jeton avec tous les droits, 32 caractères ou plus, pour les scripts. Les personnes [créent leur compte avec un lien](getting-started.md#2-creer-votre-compte) |
| `SOAIG_TLS_DIR` | `/etc/soaig/tls` | Dossier de ses clés, créées au premier démarrage. Sauvegardez-le avec la base |
| `SOAIG_JOIN_TOKEN_FILE` | aucun | Fichier où il écrit un jeton pour les gateways de la même machine. Qui le lit peut ajouter une gateway |
| `SOAIG_ADMIN_LISTEN` | `:8001` | Adresse et port de l'Admin API et du portail |
| `SOAIG_ADMIN_TLS_LISTEN` | aucun | Un second port de l'Admin API, en HTTPS, comme `:8443`, pour les programmes qui font confiance à l'autorité des gateways. Le chart Helm le règle pour les [objets `Ingress`](kubernetes-ingress.md) |
| `SOAIG_SYNC_LISTEN` | `:8005` | Adresse et port pour les gateways |
| `SOAIG_KUBERNETES_SERVICE_ACCOUNTS` | aucun | Comptes dont les pods se connectent sans certificat, comme `soaig:soaig-gateway`. Le chart Helm le règle |
| `SOAIG_KUBERNETES_WORKSPACES` | aucun | Workspace qu'un compte Kubernetes remplit avec des [objets `Ingress`](kubernetes-ingress.md), comme `soaig:soaig-ingress=kubernetes`. Le chart Helm le règle |

### Qui peut se connecter

| Variable | Par défaut | Sens |
| --- | --- | --- |
| `SOAIG_ADMIN_ALLOWED_IPS` | tout le monde | Adresses qui peuvent joindre l'Admin API et le portail, comme `10.0.0.0/8,192.0.2.7` |
| `SOAIG_ADMIN_TRUSTED_PROXIES` | aucun | Proxys devant l'Admin API, dont `X-Forwarded-For` et `X-Forwarded-Proto` sont crus |
| `SOAIG_PUBLIC_URL` | aucun | Adresse du control plane dans les navigateurs, en HTTPS. Obligatoire avec un fournisseur d'identité, et pour [laisser chacun créer son compte](admin-api.md#laisser-chacun-creer-son-compte) |
| `SOAIG_OIDC_ISSUER` | aucun | Fournisseur de l'[authentification unique](admin-api.md#authentification-unique) |
| `SOAIG_OIDC_CLIENT_ID`, `SOAIG_OIDC_CLIENT_SECRET` | aucun | Ce que le fournisseur vous a donné pour Soaig |
| `SOAIG_OIDC_NAME` | `SSO` | Nom sur le bouton du portail |
| `SOAIG_OIDC_GROUPS_CLAIM` | `groups` | Champ du jeton d'identité qui liste les groupes |
| `SOAIG_SESSION_HOURS` | `12` | Heures au bout desquelles une [session du portail](portal.md#se-connecter) se termine, 168 au plus |
| `SOAIG_SESSION_IDLE_MINUTES` | `30` | Minutes sans activité au bout desquelles une session du portail se termine, 5 ou plus, ou `off` |
| `SOAIG_ADMIN_HTTPS_ONLY` | `on` | Refuse la connexion d'un navigateur en HTTP, sauf sur `localhost`. Rien ne change pour les scripts |
| `SOAIG_ADMIN_HSTS` | `on` | Dit aux navigateurs venus en HTTPS de refuser HTTP pendant un an, sur tous les ports de cet hôte. Derrière un proxy, il faut `SOAIG_ADMIN_TRUSTED_PROXIES`. Si vos API utilisent HTTP sous le même nom, mettez `off` avant la première visite en HTTPS : un navigateur garde la règle un an |

### Ce qu'il fait

| Variable | Par défaut | Sens |
| --- | --- | --- |
| `SOAIG_PORTAL` | `on` | Le [portail d'administration](portal.md). `off` le désactive |
| `SOAIG_PLUGINS_DIR` | aucun | Schémas de [vos propres plugins](plugins.md#ecrire-un-plugin). Donnez-lui les mêmes qu'aux gateways |
| `SOAIG_MARKETPLACE` | celle de Soaig | [Catalogue de plugins](marketplace.md#utiliser-un-autre-catalogue) : une adresse ou un dossier. `off` n'installe rien |
| `SOAIG_MARKETPLACE_KEYS` | aucun | Clés publiques d'autres marketplaces, les mêmes que sur les gateways |
| `SOAIG_ACME_DIRECTORY` | celle de Let's Encrypt | Adresse de l'autorité qui signe les [certificats automatiques](admin-api.md#lets-encrypt). Jamais appelée sans eux |
| `SOAIG_UPDATE_CHECK` | `on` | Demande une fois par jour à GitHub [la dernière version](operations.md#mettre-a-jour). `off` ne demande jamais |
| `SOAIG_AUDIT_RETENTION_DAYS` | `365` | Jours au bout desquels une entrée quitte le journal d'audit pour de bon, 7 ou plus. `off` garde tout |

### Surveillance et e-mail

| Variable | Par défaut | Sens |
| --- | --- | --- |
| `SOAIG_MONITORING` | `off` | [Cherche les problèmes](monitoring.md) toutes les 10 secondes |
| `SOAIG_MCP` | `off` | Ouvre `/mcp` à [votre agent IA](monitoring.md#interroger-votre-agent-ia), en lecture seule. Active aussi la surveillance |
| `SOAIG_SMTP_SERVER` | aucun | Serveur qui [envoie les e-mails](monitoring.md#recevoir-un-e-mail), comme `smtp.example.com:587`. Active aussi la surveillance |
| `SOAIG_SMTP_FROM` | aucun | Adresse qui les envoie. Obligatoire avec un serveur |
| `SOAIG_SMTP_USERNAME`, `SOAIG_SMTP_PASSWORD` | aucun | Compte sur ce serveur, s'il en demande un |
| `SOAIG_SMTP_TLS` | `on` | `off` accepte un serveur sans TLS, et sans mot de passe |
| `SOAIG_SIEM_URL` | aucune | Adresse qui reçoit les [événements de sécurité](siem.md#depuis-le-control-plane). Active aussi la surveillance |
| `SOAIG_SIEM_FORMAT` | `json` | `json`, `splunk` ou `datadog` |
| `SOAIG_SIEM_TOKEN` | aucun | Token du destinataire |
| `SOAIG_SIEM_HEADER_NAME`, `SOAIG_SIEM_SCHEME` | ceux du format | En-tête du token, et mot placé avant lui |

!!! warning "Deux ports à garder privés"
    L'Admin API et le portail (8001) et le port d'état de la gateway (8100) ne doivent pas être joignables depuis internet.
