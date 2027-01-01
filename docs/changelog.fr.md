---
title: "Changelog : les nouveautés de chaque version"
description: "Chaque version de Soaig, la gateway API et IA open source, avec sa date et ce qu'elle améliore : plugins, protection, portail et corrections."
---

# Changelog

Ce qu'apporte chaque version de Soaig, la plus récente en premier. Avant de mettre à jour, lisez
[ce qu'il faut vérifier](operations.md#mettre-a-jour). Pour connaître la suite, voyez la [feuille de route](roadmap.md).

## 0.12.0

*30 décembre 2026.* Soaig s'allège et sert plus : 14 plugins dans l'image, les autres depuis la marketplace.

**Plus léger**

- L'image de la gateway garde [14 plugins essentiels](marketplace.md). Les 23 autres, comme `waf`, `oidc` et `llm-proxy`, s'installent depuis
  la marketplace, seulement quand vous en avez besoin.

**Plus rapide**

- Sans plugin, la gateway sert [16 % de requêtes en plus](performance.md#debit-et-latence) sur un CPU, et 6 % en plus sur quatre.
- Le HTTPS avec une nouvelle connexion pour chaque requête est maintenant plus rapide que dans la 0.10.0 et la 0.11.0.

**Nouveau**

- **[Des certificats pour vos clients](operations.md#tls-mutuel-mtls)** : Soaig les signe pour un workspace, et les révoque. Vous n'avez plus
  besoin de votre propre autorité. Si vous en avez une, donnez sa liste de révocation.
- **[Deux workspaces comparés](portal.md#comparer-deux-workspaces)** : le portail montre ce qui diffère entre la préproduction et la production.
- **[La production à part](portal.md#distinguer-la-production-du-reste)** : un workspace dit s'il sert la production.
- **[Des notes](portal.md#laisser-une-note)** sur les services, les routes et les consumers.
- **[Les plugins manquants](marketplace.md#installer-les-plugins-manquants)** : un bouton ou une commande installe ceux que vos configurations
  utilisent. Une autre [remplit un dossier](marketplace.md#sans-acces-a-internet) pour un réseau sans Internet.
- **[Réponses plus légères](plugins/traffic.md#compression)** : le plugin `compression`, dans la marketplace, utilise gzip, Brotli ou Zstandard.
- **[Ce que le cache garde](plugins/traffic.md#choisir-ce-qui-est-garde)** : `response-cache` 0.3.0, dans la marketplace, a des règles par
  chemin, en-tête, cookie ou paramètre. Il marche aussi avec la 0.8.0 et les suivantes.
- **[Horaires d'ouverture](plugins/security.md#scheduler)** : le plugin `scheduler`, dans la marketplace, ferme une API aux heures que vous
  choisissez. Il marche aussi avec la 0.11.0.
- **Marketplace** : un filtre par catégorie, un bouton pour mettre à jour un plugin, et sa description.

**Corrigé**

- Avec des milliers de clients, `waf` ne répond plus 503 tant que son moteur suit. Au-delà de ce qu'il peut inspecter, il le fait toujours.
- Sur Kubernetes, une `Gateway` dit quand son certificat est refusé.
- Un client qui reprend une ancienne session TLS ne reçoit plus `421` sans fin quand son workspace se met à demander des certificats.

**À savoir**

- La gateway prend plus de mémoire : à son pic, 9 à 14 Mo de plus sur un CPU, et 10 à 43 Mo de plus sur quatre.

**À changer**

- Installez les plugins que vous utilisez **avant** la mise à jour, et changez le nom des images : elles sont maintenant sur
  `ghcr.io/soaig-org`. Docker Hub ne reçoit plus de nouvelle version. Les [étapes](operations.md#mettre-a-jour) sont prêtes à copier.

[Toutes les notes de la 0.12.0](https://github.com/soaig-org/soaig-core/releases/tag/v0.12.0)

## 0.11.0

*30 décembre 2026.* Soaig vérifie qui appelle, et ce qu'on lui envoie : certificats, webhooks, requêtes et outils d'IA.

**Nouveau**

- **[TLS mutuel](operations.md#tls-mutuel-mtls)** : un workspace ne répond qu'aux clients qui présentent un certificat auquel vous faites
  confiance, et un service peut en demander un à Soaig.
- **[Requêtes vérifiées](plugins/security.md#request-validator)** : `request-validator` les compare au document OpenAPI de l'API, et peut refuser
  celles qui ne le respectent pas.
- **[Webhooks vérifiés](plugins/access.md#webhook-signature)** : `webhook-signature` ne laisse passer que ceux que GitHub, Stripe ou Slack ont
  signés.
- **[Des outils pour chaque consumer](plugins/ai.md#tool-acl)** : `tool-acl` choisit les outils MCP que chacun voit et appelle.
- **[Données sensibles masquées](plugins/ai.md#secret-mask)** : `secret-mask` cache les e-mails, les clés et les numéros de carte avant qu'un
  modèle ne les reçoive.
- **[Gateway API de Kubernetes](kubernetes-ingress.md#gateway-api)** : sa première version est maintenant utilisable, avec le chart Helm 0.9.0.
- **Portail** : toute personne connectée peut [lire la marketplace](marketplace.md).

**Plus léger**

- L'image de la gateway fait presque moitié moins : [25 Mo à télécharger](architecture.md#leger-par-choix) au lieu de 44 Mo.

**Plus sûr**

- `llm-proxy` n'envoie plus les cookies de vos clients au fournisseur.
- `fluent-bit` masque aussi les en-têtes où `key-auth` et `upstream-auth` lisent ou placent un secret.

**Corrigé**

- Le [contrôleur Kubernetes](kubernetes-ingress.md) joint toujours le control plane.
- `correlation-id` envoie une seule valeur quand l'en-tête est répété, et `agent-guard` accepte un historique avec des éléments inattendus.

**À savoir**

- Le HTTPS avec une nouvelle connexion pour chaque requête est 3,6 % plus lent sur un CPU.

**À changer**

- Lisez [ce qu'il faut vérifier avant la mise à jour](operations.md#mettre-a-jour) : `cors` décide maintenant seul des origines, et on ne revient
  pas à la 0.10.0 avec le TLS mutuel allumé.

[Toutes les notes de la 0.11.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.11.0)

## 0.10.0

*28 décembre 2026.* Soaig fait passer vos clients en HTTPS, et change sa clé de signature pendant que les gateways servent.

**Nouveau**

- **[Redirections](plugins/traffic.md#redirect)** : le plugin `redirect` envoie les clients vers un autre schéma, hôte ou port. Un seul réglage
  fait passer tout un workspace en HTTPS.
- **[HTTP seul ou HTTPS seul](configuration.md#quelle-route-prend-une-requete)** : avec `schemes`, une route choisit comment les clients peuvent
  l'appeler.
- **[En-têtes ajoutés](plugins/transformation.md#request-transformer)** : `headers.add` garde les valeurs envoyées par le client, et ajoute les
  vôtres.
- **[Gateway API de Kubernetes](kubernetes-ingress.md#gateway-api)** : une première version, éteinte par défaut. Ne comptez pas dessus dans la
  0.10.0 : voyez le défaut plus bas.

**Plus sûr**

- **[Une nouvelle clé de signature](deployment.md#changer-la-cle-de-signature)** : `soaigctl rotate-signing-key` change la clé qui signe les
  configurations. Les gateways l'apprennent toutes seules.

**Corrigé**

- `waf` retrouve son débit sur les requêtes JSON : environ 5 % de plus que dans la 0.9.0.

**Défaut connu**

- Le contrôleur Kubernetes peut [ne pas réussir à joindre le control plane](https://github.com/soaig-org/soaig-core/issues/243). La version 0.11.0 le corrige.

**À changer**

- Lisez [ce qu'il faut vérifier avant la mise à jour](operations.md#mettre-a-jour) : les gateways passent avant les nouveautés.

[Toutes les notes de la 0.10.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.10.0)

## 0.9.0

*27 décembre 2026.* Soaig se branche aux outils que vous avez déjà : votre fournisseur d'identité, votre SIEM, Splunk et Datadog. Il est aussi
plus simple à installer.

**Nouveau**

- **[OpenID Connect pour vos API](plugins/access.md#oidc)** : le plugin `oidc` vérifie les jetons d'une API, ou connecte les personnes à une
  application web sans rien y changer.
- **[Votre SIEM](siem.md)** : les attaques, les accès refusés, les connexions et les changements partent vers votre équipe de sécurité, au
  format OCSF.
- **[Splunk](splunk.md) et [Datadog](datadog.md)** : `http-log` leur envoie le journal d'accès sans intermédiaire, avec toutes les erreurs et
  seulement une part des succès si vous voulez.
- **[Cache sémantique pour les agents](plugins/ai.md#semantic-cache)** : la réponse finale d'un agent revient quand la même question est posée
  avec d'autres mots. Par défaut, il observe seulement.
- **[Des prix pour les tokens](plugins/traffic.md#token-prices)** de chaque modèle, et un [budget mensuel par
  utilisateur](plugins/traffic.md#consumer-budget). Vous écrivez les prix : Soaig n'en fournit aucun.
- **[Double authentification](admin-api.md#double-authentification)** dans le portail, avec une application ou par e-mail. Désactivée par
  défaut.
- **[Vos propres plugins](marketplace.md#essayer-votre-propre-plugin)** : un administrateur en envoie un sous forme de fichier, et choisit les
  workspaces qui peuvent l'utiliser. Une gateway le refuse tant que vous n'ajoutez pas `uploaded` à son `SOAIG_PLUGINS`.
- **Installation plus simple** : un lien crée le [premier administrateur](portal.md#se-connecter), et une gateway [rejoint Soaig avec un
  jeton](deployment.md#2-lancer-une-gateway), sans certificat à copier. Sur Kubernetes, le chart Helm 0.7.0 [installe aussi une
  base pour un essai](deployment.md#lessayer).
- **Portail** : [publiez une première API](portal.md#publier-une-api) en quelques questions, et voyez ce que coûtent les tokens de chaque
  modèle.

**Plus sûr**

- `soaigctl remove-gateway` [refuse les certificats d'une gateway](deployment.md#refuser-une-gateway-volee) à laquelle vous ne faites plus
  confiance.
- Le control plane limite le nombre de jetons Kubernetes qu'il vérifie pour une même adresse.

**Corrigé**

- Dans le portail, les grands nombres ont assez de place dans les formulaires.

**À changer**

- Lisez [ce qu'il faut vérifier avant la mise à jour](operations.md#mettre-a-jour) : les gateways passent avant les nouveaux plugins et
  réglages.
- `waf` inspecte environ 4 % de requêtes JSON en moins par seconde que dans la 0.8.0, à cause d'une
  nouvelle version du compilateur.

[Toutes les notes de la 0.9.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.9.0)

## 0.8.0

*26 décembre 2026.* Soaig donne à chaque workspace ses propres certificats, laisse vos équipes s'inscrire elles-mêmes, et apporte un
contrôleur pour les objets `Ingress` de Kubernetes.

**Nouveau**

- **[Ingress Kubernetes](kubernetes-ingress.md)** : une équipe publie son API avec un objet standard, et vous ajoutez les plugins dans Soaig.
  Il s'active avec le chart Helm 0.6.0.
- **[Certificats d'un workspace](admin-api.md#donner-un-certificat-a-un-workspace)** : les vôtres, ou ceux que Soaig obtient auprès de Let's
  Encrypt et renouvelle. Les clés privées sont chiffrées dans la base.
- **[Libre-service](admin-api.md#laisser-chacun-creer-son-compte)** : les personnes des domaines e-mail que vous choisissez créent leur compte et
  leur workspace. Fermé par défaut.
- **[Des conditions dans les règles du WAF](plugins/security.md#combiner-plusieurs-conditions)** : sur le chemin, la méthode, l'adresse du
  client et plus encore, dans une seule règle.
- **[Cache d'une durée fixe](plugins/traffic.md#response-cache)** : `force_ttl` garde une réponse le temps que vous choisissez, quoi que dise
  votre API.
- **[Chemins exacts](configuration.md#quelle-route-prend-une-requete)** : avec `path_type: exact`, une route prend un seul chemin, et rien en
  dessous.
- **[Des adresses qui passent toujours](plugins/security.md#geoip)** : `geoip` laisse entrer vos partenaires, quel que soit leur pays.
- **Portail** : les [réglages actifs](portal.md#voir-les-reglages-actifs) du control plane et de chaque gateway, la santé de chaque service dans
  la liste, un menu qui se réduit et un mode plein écran.

**Plus sûr**

- Les certificats entre les gateways et le control plane [se renouvellent tout seuls](deployment.md#avec-des-fichiers-plutot-que-des-jetons), sans redémarrage.
- La [surveillance](monitoring.md) vous prévient avant l'expiration de chaque certificat.
- Le portail demande confirmation avant de désactiver un plugin qui protège une API.

**Corrigé**

- `response-cache` et `llm-cache` distinguent les personnes que `jwt` accepte sans consumer.
- Un nouveau workspace ne montre plus les changements ni les problèmes d'un ancien qui portait le même nom.

**À changer**

- `soaigctl certs` est à relancer une fois, et quelques points sont [à vérifier avant la mise à jour](operations.md#mettre-a-jour).
- Dans le portail, la page **Quotas** s'appelle maintenant **Budgets de tokens**.

[Toutes les notes de la 0.8.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.8.0)

## 0.7.0

*25 décembre 2026.* Vous donnez un budget mensuel à une API, vous dites qui contacter pour un workspace, et le portail a un nouveau thème clair.

**Nouveau**

- **[Budget d'une API](plugins/traffic.md#cost-budget)** : une fois dépensé, Soaig vous prévient ou refuse les appels jusqu'au mois suivant.
- **[Responsable d'un workspace](portal.md#choisir-qui-contacter)** : chacun voit à qui s'adresser, avec un bouton pour lui écrire.
- **[Droits par workspace](portal.md#utilisateurs-et-roles)** : choisis dans un seul onglet, sur la page d'un utilisateur. Vous pouvez
  fermer un workspace à quelqu'un qui voit tous les autres.
- **Portail** : un thème clair qui l'est partout, le YAML et la commande `curl` derrière un bouton **Code**, les clusters à côté de
  l'infrastructure dans le menu, et la priorité habituelle de chaque plugin dans son formulaire.
- **Accessibilité** : le portail en dit plus aux lecteurs d'écran, et garde le focus du clavier.

**À changer**

- `fallbacks` de `llm-proxy` est déprécié et disparaît dans la version 1.0. [Utilisez
  `providers`](ai-gateway.md#quand-un-fournisseur-est-en-panne).
- Quelques points [à vérifier avant la mise à jour](operations.md#mettre-a-jour), surtout si vous avez écrit vos propres plugins.

**Plus léger**

- La gateway arrête le moteur du WAF et celui de `data-mapper` quand plus rien ne les utilise.

[Toutes les notes de la 0.7.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.7.0)

## 0.6.0

*24 décembre 2026.* Vous installez des plugins depuis le portail, vous tenez pendant une attaque, et vous montrez l'état de vos API à vos
clients.

**Nouveau**

- **[Marketplace](marketplace.md)** : un administrateur installe un plugin, ou change sa version, sur toutes les gateways sans redémarrage.
- **[Mode sous attaque](plugins/security.md#under-attack)** : les clients avec une clé passent comme d'habitude, les autres sont ralentis ou
  refusés. Le mode s'arrête seul.
- **[Page de statut](monitoring.md#publier-une-page-de-statut)** : une page publique avec l'état des services que vous choisissez, sur
  30 jours.
- **Portail** : [qui reçoit les problèmes par e-mail](portal.md#recevoir-les-problemes-par-e-mail), et des jetons qui [ne font que
  surveiller](monitoring.md#creer-un-jeton-qui-ne-fait-que-surveiller), pour un agent IA. Il prévient avant de perdre un changement non
  enregistré.

**Plus rapide**

- Sur un CPU, les réponses de 64 Ko vont 2,3 fois plus vite et celles de 1 Mo 2,7 fois. Avec le journal d'accès, la gateway sert 30 % de
  requêtes en plus.
- `jwt` vérifie une seule fois la signature d'un jeton : 50 à 60 % de requêtes en plus quand un client renvoie le même.
- En échange, les petites réponses sont 4 à 7 % plus lentes.

**Corrigé**

- Le moteur du [WAF](waf.md) prend environ 70 Mo de mémoire au plus dans nos mesures, quel que soit le nombre de connexions.
- Une réponse avec plus de 4 Ko d'en-têtes, comme de gros cookies, ne donne plus de 502.
- Une adresse que le DNS ne connaît pas ne ralentit plus les requêtes tant qu'une autre fonctionne.
- `jwt` continue de servir quand l'émetteur ne répond pas.

[Toutes les notes de la 0.6.0, en anglais](https://github.com/soaig-org/soaig-core/releases/tag/v0.6.0)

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
