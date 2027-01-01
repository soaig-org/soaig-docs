---
title: "Admin API : configurer la gateway en REST"
description: "L'Admin API de Soaig : authentification, ressources, exemples avec curl et état des gateways."
---

# Admin API

Le control plane sert une API REST, que [`soaigctl`](configuration.md#la-ligne-de-commande) utilise aussi. Son contrat complet est
[`api/openapi.yaml`](https://github.com/soaig-org/soaig-core/blob/main/api/openapi.yaml), également servi
par un control plane lancé, à l'adresse `/openapi.yaml`.

!!! warning "Gardez-la privée"
    L'Admin API parle HTTP en clair. Laissez-la sur un réseau privé ou derrière un proxy TLS.
    `SOAIG_ADMIN_ALLOWED_IPS` limite aussi qui peut l'atteindre, comme `10.0.0.0/8,192.0.2.7`.

## Le portail

Le control plane sert aussi une interface web, à l'adresse `/portal/` : <http://localhost:8001/portal/> en développement.
Elle montre le trafic des gateways et change leur configuration, avec la même API. Connectez-vous avec le jeton
d'administrateur, puis créez un compte pour chaque personne. `SOAIG_PORTAL=off` la désactive. Son [manuel](portal.md) montre chaque écran.

## Premier appel

Avec le [démarrage rapide](getting-started.md), le jeton est dans `.env` :

```bash
export SOAIG_ADMIN_TOKEN=$(sed -n 's/^SOAIG_ADMIN_TOKEN=//p' .env)
curl -X POST http://localhost:8001/v1/workspaces/default/services \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"name": "httpbin", "protocol": "https", "host": "httpbin.org"}'
```

## Ressources

Elles se trouvent sous `/v1/workspaces/{workspace}/`, avec les [mêmes champs](configuration.md) que dans un fichier. Chacune peut être listée, créée, lue, remplacée et
supprimée.

| Ressource | Ce que c'est |
| --- | --- |
| `services` | Une API derrière la gateway |
| `routes` | Les requêtes qui vont vers un service |
| `upstreams` | Un ensemble d'adresses qui se partagent le trafic d'un service |
| `consumers` | Une application ou une personne qui appelle les API |
| `keys` | Une clé d'API d'un consumer |
| `plugins` | Un [plugin](plugins.md), rattaché à un workspace, un service, une route ou un consumer |

`PUT /v1/workspaces/{workspace}/config` applique un fichier entier d'un coup. Avec `?dry_run=true`, il
liste seulement les changements.

`/v1/workspaces/{workspace}/alerts` dit qui [reçoit les problèmes par e-mail](monitoring.md#recevoir-un-e-mail), et
`/v1/workspaces/{workspace}/status-page` ouvre une [page de statut publique](monitoring.md#publier-une-page-de-statut).

## Utilisateurs et rôles

Chaque personne reçoit un compte, avec un rôle dans chaque workspace. Le rôle du workspace `*` vaut pour tous, y
compris les prochains, et celui d'un workspace l'y remplace.

| Qui | Ce que la personne peut faire |
| --- | --- |
| Administrateur | Tout : les utilisateurs, les workspaces et chaque configuration |
| `editor` | Changer la configuration d'un workspace |
| `viewer` | La lire |
| `none` | Rien. Ce rôle ferme un workspace que celui de `*` ouvre |

Le jeton d'administrateur crée le premier compte. Le journal d'audit dit ensuite qui a changé quoi, avec le contenu
avant et après :

```bash
curl -X POST http://localhost:8001/v1/users \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"name": "ada", "first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com",
       "password": "change me at once", "roles": {"default": "editor"}}'
curl "http://localhost:8001/v1/audit?workspace=default" -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN"
```

Le prénom, le nom et l'adresse e-mail sont facultatifs. Chacun se connecte avec son identifiant ou avec son adresse, qui
n'appartient qu'à un seul compte. Le journal d'audit dit que ces informations ont changé, sans les montrer.

Un mot de passe a 12 caractères ou plus, et 15 pour un administrateur. Soaig refuse ceux qui se devinent facilement, comme un mot courant
suivi d'une année, ou le nom de la personne. Un mot de passe existant marche jusqu'à son changement.

Un script utilise un jeton qui porte un nom et une date de fin, avec les droits de son utilisateur.

### Double authentification

Une nouvelle installation demande un second facteur à tous ceux qui ont un mot de passe : le code d'une application d'authentification. Une
installation créée avant la 0.13.0 ne le fait pas, tant qu'un administrateur ne l'impose pas. Vous choisissez, pour tout le monde à la fois, ce qui
est accepté, dans **Utilisateurs** sur le portail ou avec l'API :

```bash
curl -X PUT http://localhost:8001/v1/second-factor \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"methods": ["app", "email"]}'
```

| Méthode | Ce que la personne donne | Ce qu'il faut au control plane |
| --- | --- | --- |
| `app` | Le code d'une application comme Google Authenticator ou Microsoft Authenticator | Le fichier `encryption.key` dans `SOAIG_TLS_DIR`, que crée `soaigctl certs` |
| `email` | Un code reçu par e-mail | [`SOAIG_SMTP_SERVER`](settings.md#surveillance-et-e-mail), et une adresse pour chaque utilisateur |

Avec `app` seul, chaque personne ajoute l'application à sa prochaine connexion. Avec les deux, elle reçoit un code par
e-mail, sauf si elle ajoute une application sur la page de son compte. Une liste vide revient au mot de passe seul.

- **Imposer une autre méthode ferme les sessions des autres utilisateurs.** Prévenez-les d'abord.
- **Un téléphone perdu** : un des dix codes de secours le remplace. Sans eux, un administrateur retire l'application sur la
  page de l'utilisateur, ou avec `DELETE /v1/users/{name}/authenticator`.
- **Des codes faux** : après cinq, le compte attend avant le suivant, jusqu'à une heure.

!!! warning "Ce qu'elle ne couvre pas"
    Les jetons, `SOAIG_ADMIN_TOKEN` compris, ouvrent l'Admin API sans second facteur. Les comptes d'un fournisseur
    d'identité ne changent pas non plus : imposez-y le second facteur.

### Authentification unique

Chacun peut aussi ouvrir le portail avec son compte d'entreprise, grâce au fournisseur OpenID Connect de celle-ci :

1. Chez le fournisseur, créez un client avec l'adresse de retour `<SOAIG_PUBLIC_URL>/v1/session/oidc/callback`.

2. Donnez ces variables au control plane, puis relancez-le :

    | Variable | Sens |
    | --- | --- |
    | `SOAIG_OIDC_ISSUER` | Adresse du fournisseur |
    | `SOAIG_OIDC_CLIENT_ID`, `SOAIG_OIDC_CLIENT_SECRET` | Ce que le fournisseur vous a donné pour Soaig |
    | `SOAIG_PUBLIC_URL` | Adresse du control plane dans les navigateurs, en HTTPS |
    | `SOAIG_OIDC_NAME` | Nom sur le bouton du portail, `SSO` par défaut |
    | `SOAIG_OIDC_GROUPS_CLAIM` | Champ du jeton d'identité qui liste les groupes, `groups` par défaut |

3. Donnez des droits aux groupes du fournisseur. Une personne qui n'en a aucun ne peut pas se connecter :

```bash
curl -X PUT http://localhost:8001/v1/groups/platform-team \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"administrator": false, "roles": {"default": "editor"}}'
```

!!! warning "Un viewer lit aussi les secrets"
    Un secret écrit dans les réglages d'un plugin est gardé et renvoyé tel quel, voir
    [les limites connues](security.md#limites-connues).

## Laisser chacun créer son compte

Un administrateur peut ouvrir l'inscription aux adresses e-mail de certains domaines. Chaque personne crée alors un
compte, et un workspace qu'elle modifie. L'inscription est fermée par défaut.

1. Donnez `SOAIG_PUBLIC_URL` au control plane, et un moyen de savoir qui sont les personnes : `SOAIG_SMTP_SERVER` et
   `SOAIG_SMTP_FROM` pour leur envoyer un lien par e-mail, ou votre
   [fournisseur d'identité](#authentification-unique). Vous pouvez avoir les deux. Voir
   [les réglages](settings.md#control-plane).

2. Faites pointer `*.apis.example.com` vers les gateways, avec votre propre domaine.

3. Ouvrez l'inscription, dans **Utilisateurs** sur le portail ou avec l'API :

```bash
curl -X PUT http://localhost:8001/v1/sign-up \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"enabled": true, "email_domains": ["example.com"], "host_domain": "apis.example.com",
       "plugins": ["key-auth", "rate-limiting"], "cluster": null}'
```

Sur la page de connexion, la personne choisit **Créer un compte** :

- Avec un e-mail, elle reçoit un lien. Il fonctionne une fois, pendant une heure. Elle choisit un seul nom, pour son
  compte et pour son workspace, et un mot de passe.
- Avec le fournisseur d'identité, elle s'y connecte, puis choisit seulement le nom de son workspace. C'est pour les
  personnes dont les groupes ne donnent aucun droit dans Soaig. Les autres sont connectées avec leurs droits.

Le workspace `shop` ne sert que `shop.apis.example.com`. La personne n'en voit aucun autre, sauf si un groupe lui donne
plus de droits.

`plugins` liste ce que les nouveaux workspaces peuvent utiliser, et `null` permet tout. `cluster` nomme le cluster qui les
sert. Avec `null`, seules les gateways sans cluster le font. Un changement ne vaut que pour les prochains workspaces.

!!! warning "Ne l'ouvrez qu'à des personnes de confiance"
    Qui modifie un workspace peut faire appeler aux gateways toute adresse qu'elles atteignent, y compris celles de votre
    réseau privé.

Les domaines e-mail valent aussi pour les personnes du fournisseur d'identité. Une adresse qu'il signale comme non
vérifiée est refusée.

Une personne qui s'en va garde un compte avec mot de passe jusqu'à ce qu'un administrateur le supprime. Un compte du
fournisseur d'identité n'ouvre plus Soaig dès que le fournisseur refuse la personne.

## Réserver des hôtes à un workspace

Les workspaces partagent les hôtes et les chemins des gateways. Sans limite, la route d'un `editor` peut prendre le trafic
d'un autre workspace. Depuis la version 0.4.0, un administrateur donne à un workspace les hôtes qu'il sert :

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"hosts": ["shop.example.com", "*.shop.example.com"]}'
```

- Une route sans hôte sert tous ces hôtes, et suit la liste quand elle change. Jusqu'à la version 0.4.0, elle était
  refusée.
- Une route peut toujours nommer ses hôtes, parmi ceux-ci. `*.shop.example.com` couvre tous les hôtes en dessous.
- Les autres workspaces ne peuvent pas utiliser ces hôtes, sauf si un administrateur leur donne les mêmes.
- Une liste qu'une route existante ne respecte pas est refusée, avec le nom de la route.
- `null` retire la limite : une route sans hôte répond alors sur tous les hôtes. Une liste vide n'autorise aucune route.

!!! warning "Avant de revenir à la version 0.4.0"
    Elle refuse tout changement tant qu'un workspace avec une liste a une route sans hôte. Nommez d'abord les hôtes dans ces
    routes.

!!! warning "Donnez une liste à chaque workspace"
    Un workspace sans liste peut avoir une route sans hôte. Elle reçoit alors les requêtes vers vos hôtes réservés qu'aucune
    autre route ne prend. Quand chaque workspace a sa liste, cela ne peut pas arriver.

## Donner un certificat à un workspace

Les gateways servent les [hôtes d'un workspace](#reserver-des-hotes-a-un-workspace) en HTTPS avec ses propres certificats. Sans
liste d'hôtes, ce sont ceux que nomment ses routes. Les gateways ont besoin d'[HTTPS](operations.md#https), et seul un administrateur change
les certificats.

### Votre certificat

Donnez le certificat en PEM, suivi de ceux de son autorité, et sa clé privée :

```bash
jq -n --rawfile certificate shop.crt --rawfile private_key shop.key '$ARGS.named' \
  | curl -X PUT http://localhost:8001/v1/workspaces/default/certificates/main \
      -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d @-
```

- Le certificat doit nommer un hôte du workspace. Il ne sert que pour ces hôtes, au plus tard 10 secondes après.
- Un autre `PUT` sur le même nom le remplace, sans redémarrage.
- `GET /v1/workspaces/default/certificates` dit quand chaque certificat expire. Aucune réponse ne donne de clé privée.

!!! warning "Protégez les clés privées"
    La base les garde chiffrées avec `encryption.key`, un fichier du dossier `SOAIG_TLS_DIR` du control plane. Une installation plus
    ancienne le crée quand vous relancez [`soaigctl certs`](deployment.md#avec-des-fichiers-plutot-que-des-jetons) avec les mêmes options.
    Gardez-en une copie : sans ce fichier, vous devrez redonner vos certificats.

    L'Admin API refuse une clé privée qui arrive en clair d'une autre machine. Placez-la derrière un proxy en HTTPS qui envoie
    `X-Forwarded-Proto`, et nommez ce proxy dans `SOAIG_ADMIN_TRUSTED_PROXIES`.

### Let's Encrypt

Le control plane peut aussi obtenir les certificats auprès de [Let's Encrypt](https://letsencrypt.org/fr/), et les renouveler à
temps :

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"automatic_certificates": true}'
```

Chaque hôte reçoit son propre certificat, sauf si vous en avez donné un valide. Le `GET` ci-dessus dit ce qui a été obtenu, ce qui
a échoué et pourquoi, et quand le control plane réessaie.

- Le workspace a besoin d'[une liste d'hôtes](#reserver-des-hotes-a-un-workspace) : ceux que nomment ses routes ne suffisent pas ici.
- Le DNS doit mener chaque hôte aux gateways, et le port 80 d'Internet à leur port 8000 : Let's Encrypt y fait son contrôle.
- Le control plane a besoin d'un accès à Internet et de `encryption.key`. Les gateways, non.
- Un hôte comme `*.shop.example.com` est laissé de côté : donnez-lui votre propre certificat.
- Quand un répartiteur de charge termine HTTPS devant les gateways, le certificat va sur le répartiteur.
- Cet interrupteur accepte les [conditions de Let's Encrypt](https://letsencrypt.org/repository/), qui publie le nom de chaque hôte
  qu'il signe.

## Choisir les plugins d'un workspace

Chaque workspace peut utiliser tous les plugins. Depuis la version 0.5.0, un administrateur peut les choisir :

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"plugins": ["key-auth", "rate-limiting"]}'
```

- La liste n'active rien. Elle dit ce que le workspace peut utiliser, et vaut pour tout le monde, administrateurs compris.
- Une liste qui oublie un plugin utilisé est refusée, avec le nom de ce qui l'utilise. Un plugin désactivé compte aussi.
- `null` autorise de nouveau tous les plugins, y compris les futurs. Une liste vide n'en autorise aucun.
- Cette requête ne change pas les hôtes, et celle des hôtes ne change pas les plugins.

Pour choisir ce qu'une gateway charge, quel que soit le workspace, utilisez [`SOAIG_PLUGINS`](architecture.md#leger-par-choix).

## Dire quels workspaces servent la production

Depuis la version 0.12.0, un administrateur peut donner un type à un workspace, `production` ou `non-production` :

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"type": "production"}'
```

Le portail le montre à toutes les personnes qui peuvent lire le workspace. C'est une étiquette : les gateways ne la reçoivent pas. Un
workspace n'en a pas, `null`, tant que personne n'a choisi.

## Dire qui est responsable d'un workspace

Un administrateur nomme un utilisateur, que les membres du workspace peuvent contacter :

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"manager": "ada"}'
```

Toutes les personnes qui peuvent lire le workspace reçoivent son nom et son adresse e-mail dans `manager_profile`. Cela ne lui donne aucun
droit. `null` retire le responsable, comme la suppression de cet utilisateur.

## Vérifiée avant d'être enregistrée

Un changement est vérifié dans son ensemble. Une configuration qu'une gateway ne pourrait pas exécuter est
refusée, avec la liste de ses problèmes. Une fois acceptée, elle publie une nouvelle version, que les
gateways appliquent en quelques secondes.

## État de la plateforme

| Adresse | Ce qu'elle indique |
| --- | --- |
| `GET /v1/data-planes` | Les gateways, leur état, et celles à mettre à jour. Aussi la dernière version de Soaig, quand elle est plus récente |
| `GET /v1/clusters` | Les [clusters de gateways](deployment.md#separer-les-projets) et leurs workspaces |
| `GET /v1/activity` | Quels services répondent, et quels consumers les utilisent |
| `GET /v1/token-budgets` | Ce que chaque consumer a consommé de son [budget de tokens de LLM](ai-gateway.md#suivre-le-budget-de-chaque-consumer) |
| `GET /v1/costs` | Ce que coûtent chaque mois les [appels et les tokens qui ont un prix](plugins/traffic.md#pricing), en JSON ou en CSV |
| `GET /v1/findings` | Ce que le [pare-feu](waf.md) a trouvé depuis un jour |
| `GET /v1/bans` | Les adresses que le plugin [`ban`](plugins/security.md#ban) refuse |
| `GET /v1/problems` | Les [problèmes](monitoring.md) que la surveillance a trouvés |
| `GET /v1/cost-budgets` | Ce qui est dépensé ce mois-ci des [budgets de vos API](plugins/traffic.md#cost-budget) |
| `GET /v1/traffic/countries` | Combien de requêtes sont venues de chaque pays depuis une heure, avec le plugin [geoip](plugins/security.md#geoip) |
| `GET /v1/settings` | Les [réglages actifs](portal.md#voir-les-reglages-actifs), pour les administrateurs. Un secret n'est jamais montré |
| `GET /v1/snapshot` | La version de la configuration active |
| `GET /v1/plugins` | Les plugins disponibles et le schéma de leur configuration |
| `GET /v1/marketplace`, `GET /v1/installed-plugins` | Les plugins de la [marketplace](marketplace.md), et ceux qui sont installés |
| `POST /v1/installed-plugins` | Envoie [votre propre plugin](marketplace.md#essayer-votre-propre-plugin). `PUT /v1/installed-plugins/{name}/workspaces` choisit qui peut l'utiliser |
| `GET /metrics` | Les [métriques du control plane](integrations.md#savoir-quelles-gateways-sont-en-retard), pour Prometheus |
| `GET /healthz`, `GET /readyz` | Si le processus tourne, si la base de données répond |
