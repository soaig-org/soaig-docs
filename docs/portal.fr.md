---
title: "Portail d'administration : le manuel illustré"
description: "Utiliser le portail de Soaig : suivre le trafic, publier et protéger une API, gérer les clés, les utilisateurs et le journal d'audit."
---

# Portail d'administration

Le portail est l'interface web de Soaig. Vous y suivez le trafic de vos gateways, et vous changez leur configuration sans
écrire de fichier.

<!-- screenshot: fleet | La page Flotte : requêtes par seconde, erreurs et état de chaque workspace -->

Les copies d'écran montrent la version 0.12.0, avec les API d'une boutique imaginaire. Cliquez sur l'une d'elles pour la
voir en grand.

## Se connecter

Le control plane sert le portail à l'adresse `/portal/`. Sur votre ordinateur, il se trouve sur
<http://localhost:8001/portal/>. Pour lancer Soaig, voyez [Démarrage rapide](getting-started.md).

<!-- screenshot: sign-in | La page où le premier administrateur choisit son nom et son mot de passe -->

La première fois, personne n'a encore de compte :

1. Lancez `soaig-control-plane admin-link` dans le conteneur du control plane. La page donne la commande pour
   Docker Compose, et Helm affiche celle pour Kubernetes.
2. Ouvrez le lien qu'elle écrit, et choisissez votre nom et votre mot de passe.

Vous êtes le premier administrateur. Le lien marche une fois, pendant une heure. La même commande donne un nouveau mot de passe à qui a
perdu le sien : choisissez le nom du compte existant. Il devient administrateur.

Quand le control plane connaît [le fournisseur de votre entreprise](admin-api.md#authentification-unique), la page a aussi
un bouton pour se connecter avec lui.

La page demande ensuite un code, sauf si un administrateur a choisi [une autre règle](admin-api.md#double-authentification). La première fois, scannez le code QR avec votre application d'authentification, saisissez les six chiffres, et gardez
les dix codes de secours : ils ne sont montrés qu'une fois.

Quand le control plane a un jeton dans `SOAIG_ADMIN_TOKEN`, la page l'accepte aussi. Gardez-le pour les scripts : il n'appartient à
personne, et le journal d'audit ne peut donc pas dire qui s'en est servi. Une session se termine au bout de
12 heures, après 30 minutes sans activité, ou quand vous fermez l'onglet. `SOAIG_SESSION_HOURS` et `SOAIG_SESSION_IDLE_MINUTES` changent ces durées.

Depuis une autre machine, ouvrez le portail en HTTPS : en HTTP, il refuse la connexion, car n'importe qui sur le chemin pourrait lire votre
mot de passe. Placez devant lui un proxy avec un certificat, ou passez par un tunnel, comme le montre le
[démarrage rapide](getting-started.md#sur-un-serveur). Une installation créée avant la 0.13.0 avertit seulement, tant que vous ne mettez pas
`SOAIG_ADMIN_HTTPS_ONLY` à `on`.

## Se repérer

Le menu de gauche a trois parties :

- **Flotte**, **Infrastructure**, **Clusters**, **Sécurité** et **Budgets de tokens** : les gateways, leur trafic, ce qu'elles
  servent, les attaques qu'elles trouvent, et les tokens de LLM qu'elles comptent.
- **Workspace** : les API et leurs règles. La liste, en haut, change de workspace.
- **Utilisateurs**, **Alertes par email**, **Marketplace**, **Paramètres** et **Journal d'audit** : qui peut faire quoi, qui est prévenu d'un
  problème, les plugins à installer, les réglages actifs, et qui a changé quoi. Seul un administrateur voit les quatre premiers.

En bas, vous lisez la version du control plane. Après un changement, la page **Flotte** dit quelles gateways l'utilisent : toutes sont
synchronisées en quelques secondes.

**Réduire le menu** n'en garde que les icônes, et **Plein écran** cache le reste du navigateur, pour un écran au mur.

Dans la barre du haut, vous choisissez la langue et le thème, clair ou sombre, et vous ouvrez votre compte.

<!-- screenshot: palette | La fenêtre de recherche, avec les objets dont le nom contient « orders » -->

`Ctrl K`, ou `⌘K` sur un Mac, ouvre la recherche. Tapez quelques lettres d'une page, d'un objet ou d'une action comme
« nouvelle route », puis `Entrée`. Le portail marche aussi sur un téléphone.

## Suivre le trafic

**Flotte** montre les requêtes par seconde, la part d'erreurs 5xx et les connexions ouvertes de toutes les gateways
réunies. La page se met à jour toute seule. Passez le pointeur sur la courbe pour lire un instant précis.

La courbe commence quand vous ouvrez le portail : il ne garde pas d'historique. Pour en avoir un, branchez
[Prometheus et Grafana](integrations.md).

En dessous, un résumé des workspaces montre d'abord ceux qui demandent une action. Vient ensuite la liste des gateways :

| État | Sens |
| --- | --- |
| Synchronisée | La gateway utilise la dernière configuration |
| Synchronisation | Elle n'a pas encore appliqué la dernière |
| Configuration refusée | Elle garde la précédente. Sa page dit pourquoi |
| Hors ligne | Elle a manqué trois [rapports](settings.md), et se tait depuis 30 secondes au moins. Elle sert peut-être encore vos clients |

Le tableau donne aussi la version de Soaig de chaque gateway. **À mettre à jour** signale celles qui sont plus anciennes
que le control plane : elles refusent une configuration qui utilise des fonctions plus récentes. **Clusters** les compte
pour chaque cluster. Pour recevoir une alerte, voyez
[Savoir quelles gateways sont en retard](integrations.md#savoir-quelles-gateways-sont-en-retard).

Quand une route a le plugin [geoip](plugins/security.md#geoip), une carte montre combien de requêtes sont venues de chaque pays depuis
une heure. Passez le pointeur sur un disque, ou sur une ligne du tableau, pour le lire. Les routes sans ce plugin ne sont pas
comptées.

<!-- screenshot: countries | La carte des requêtes par pays, depuis une heure -->

Quand une version plus récente de Soaig est publiée, un bandeau en haut de chaque page donne le lien vers ses notes de version.
Une fois fermé, il ne revient plus dans ce navigateur pour cette version. [Mettre à jour](operations.md#mettre-a-jour) explique
comment le désactiver pour tout le monde.

Choisissez une gateway pour voir son détail.

<!-- screenshot: gateway | La page d'une gateway : son trafic, sa version, sa mémoire et la santé de ses cibles -->

**Santé des cibles** montre quelles adresses de vos API répondent. Ici, `catalog-2` est en panne : la gateway envoie son
trafic à `catalog-1`.

**Ajouter une gateway** écrit la commande qui en lance une nouvelle, avec un jeton qui marche une fois. Copiez-la avant de fermer la
fenêtre : le jeton n'est plus montré ensuite. Voyez [Lancer une gateway](deployment.md#2-lancer-une-gateway).

<!-- screenshot: new-gateway | La fenêtre qui ajoute une gateway, avec sa commande et son jeton -->

## Voir toute la plateforme

**Infrastructure** dessine la plateforme sur une page : le control plane, les gateways, les services de chaque workspace et
les consumers qui les utilisent.

<!-- screenshot: infrastructure | La carte de l'infrastructure : trois gateways, les services de la boutique et les consumers actifs -->

Un service montre la dernière réponse 5xx des deux dernières minutes, ou les cibles en panne. Un consumer apparaît pendant
cinq minutes après une requête faite avec sa clé ou son jeton. La liste, en haut, garde un seul workspace.

**Clusters** regroupe les gateways par projet. Vous y choisissez les workspaces que sert chaque cluster, voyez
[Séparer les projets](deployment.md#separer-les-projets).

## Publier une API

Deux objets suffisent : un **service** dit où se trouve votre API, une **route** dit quelles requêtes y vont.

**Publier une API**, sur la page **Services**, crée les deux à partir de quelques questions, et une clé pour le premier client si vous
voulez.

<!-- screenshot: publish | La page qui publie une API en quelques questions -->

Pour choisir chaque réglage, créez-les un par un.

### 1. Créer le service

Ouvrez **Services**, puis **Nouveau service**. Donnez-lui un nom, puis l'hôte et le port de votre API. Les autres champs
ont une valeur par défaut.

<!-- screenshot: service | Le formulaire d'un nouveau service -->

Le bouton **Code**, en haut de la page, montre la même chose en YAML et en `curl`. Copiez-la pour recommencer depuis Git ou depuis un
script. Les autres formulaires ont le même bouton.

<!-- screenshot: code | La fenêtre du bouton Code : une route en YAML, à copier -->

### 2. Créer la route

Sur la page du service, choisissez **Nouvelle route** : le service est déjà rempli. Donnez un hôte, un chemin, ou les deux.

<!-- screenshot: route | La route « orders » : son hôte, son chemin et ses méthodes -->

**Retirer le chemin** enlève le chemin de la route avant d'appeler votre API : `/orders/42` arrive sous la forme `/42`.
Décochez la case si votre API attend le chemin entier.

Choisissez **Créer**. Les gateways servent votre API quelques secondes plus tard.

### Répartir le trafic entre plusieurs adresses

Créez un **upstream** avec les adresses de votre API, puis choisissez-le dans le service. Activez son contrôle de santé :
une adresse qui ne répond plus ne reçoit plus de trafic jusqu'à son retour.

### Arrêter un service ou une route

La liste des services dit la santé de chacun. Cette liste et celle des routes ont un interrupteur. Coupez-le, et les requêtes
reçoivent un 503 quelques secondes plus tard. Un service arrêté arrête toutes ses routes. Rien n'est perdu : rallumez-le, et le trafic revient.

### Laisser une note

Le formulaire d'un service, d'une route ou d'un consumer se termine par **Notes** : écrivez-y pourquoi il existe, à qui s'adresser, ou que
vérifier avant un changement. Tous ceux qui lisent le workspace le voient. Un changement des notes seules n'envoie rien aux gateways.

## Protéger une API

Chaque règle est un [plugin](plugins.md). Sur la page d'une route, ouvrez l'onglet **Plugins**, choisissez **Ajouter un plugin**,
puis le plugin voulu.

<!-- screenshot: plugins | Le catalogue des plugins, par catégorie -->

Un service, un consumer et un workspace ont le même onglet. Un plugin du workspace s'applique à tout son trafic.

L'onglet montre tout ce qui s'applique à cet endroit, du premier au dernier à s'exécuter, avec ce qui vient du service ou du
workspace. Pour changer l'ordre, glissez un plugin ou utilisez ses flèches : voyez [Ordre des plugins](plugins/order.md).

<!-- screenshot: order | Les plugins de la route « orders », du premier au dernier exécuté -->

### Demander une clé d'API

1. Dans l'onglet **Plugins** de la route, ajoutez `key-auth`. Les appels sans clé reçoivent alors une réponse `401`.
2. Dans **Consumers**, créez l'application qui appelle votre API.
3. Sur sa page, choisissez **Nouvelle clé d'API**. Vous pouvez lui donner une date de fin.

<!-- screenshot: key | La fenêtre qui montre une nouvelle clé d'API, une seule fois -->

!!! warning "La clé ne s'affiche qu'une fois"
    Copiez-la tout de suite. Soaig n'en garde que le hash : si vous la perdez, supprimez-la et créez-en une autre.

L'application envoie sa clé dans l'en-tête `X-API-Key`. Pour en utiliser
[un autre](plugins/access.md#choisir-len-tete-de-la-cle), changez `header_names` dans les réglages du plugin.

### Poser un quota

Ajoutez le plugin `rate-limiting` à la route, avec une ou plusieurs limites.

<!-- screenshot: quota | Les réglages d'un quota : 250 requêtes par seconde et un million par jour -->

Par défaut, chaque consumer a son propre quota. Pour suspendre un plugin, utilisez son interrupteur
dans la liste des plugins. Le portail demande d'abord confirmation quand ce plugin protège une API.

!!! warning "Supprimer un plugin peut ouvrir une API"
    Sans son plugin `key-auth`, une route répond à tout le monde.

### Lire ce que trouve le WAF

La page **Sécurité** montre ce que le plugin [`waf`](plugins/security.md#waf) a trouvé depuis 24 heures : les requêtes suspectes par
heure, et les routes visées. Choisissez une route pour voir les règles les plus touchées et ses dernières requêtes. **Détails**
explique pourquoi une requête ressemble à une attaque : ses règles, et les champs où elles s'appliquent. La valeur des champs
ne quitte jamais la gateway.

<!-- screenshot: attacks | Les attaques sur le catalogue : les règles les plus touchées et les dernières requêtes suspectes -->

Quand une route a le plugin [geoip](plugins/security.md#geoip), une carte montre les pays d'où viennent ces requêtes, avec les
adresses bannies. Choisissez un pays pour ne voir que ses requêtes.

Quand vous savez qu'une requête est sans danger, choisissez **Ignorer…** à côté de sa règle. Le portail propose le champ, puis
ajoute l'exception au plugin. Quand il ne reste que des attaques, passez le `mode` du plugin à `block`.

Les gateways gardent ces résultats en mémoire, et une gateway qui redémarre oublie les siens. Pour un historique plus long, ou
pour recevoir une alerte, utilisez la métrique `soaig_waf_requests_total` dans Prometheus, ou envoyez les journaux avec
`http-log` ou `fluent-bit`.

### Tenir pendant une attaque

Quand une attaque vient de nombreuses adresses à la fois, ouvrez la page **Sécurité** et choisissez **Mode sous attaque…**. Les clients
avec une clé valide passent comme d'habitude, et les autres sont ralentis, ou tous refusés si vous préférez.

<!-- screenshot: under-attack | La fenêtre qui active le mode : quand il s'arrête, et ce qui arrive aux clients sans clé -->

Le mode s'arrête seul après une heure, sauf si vous choisissez une autre durée. D'ici là, un avis sur la même page compte les requêtes
refusées, et permet d'arrêter le mode ou de le prolonger d'une heure. Voyez le plugin
[`under-attack`](plugins/security.md#under-attack).

### Suivre les budgets de tokens

Quand le plugin [`token-budget`](plugins/ai.md#token-budget) limite les appels à vos modèles, la page **Budgets de tokens** montre ce
que chaque consumer a consommé aujourd'hui ou ce mois-ci, ce qui lui reste, et quand le compte revient à zéro. Les plus proches de leur limite
viennent en premier.

<!-- screenshot: quotas | Les budgets de tokens des consumers : un est épuisé, un autre presque -->

**Bientôt épuisé** apparaît à partir de 80 % du budget, et **Épuisé** quand la gateway refuse les appels suivants. Pour donner plus de
tokens à un consumer, choisissez le budget dans la dernière colonne. **Définir un budget** en crée un, pour tous ou pour un seul
consumer.

Un consumer apparaît après son premier appel du jour ou du mois. Les jours et les mois passés ne sont pas gardés.

### Lire les coûts

Quand le plugin [`pricing`](plugins/traffic.md#pricing) donne un prix à vos appels, la page **Coûts** montre ce que coûte le mois jusqu'ici, ce
qu'il coûtera au même rythme, et ce qu'a coûté le mois précédent. Le menu affiche cette page dès qu'un premier appel a un prix.

Les [budgets](plugins/traffic.md#cost-budget) du mois en cours viennent d'abord, le plus proche de sa fin en haut. Chacun montre ce qui est
dépensé, et si les appels sont refusés. Choisissez son nom pour le modifier.

<!-- screenshot: costs | Les coûts du mois : le budget d'une API, puis chaque consumer -->

Regroupez les coûts par consumer, service, route ou workspace, et choisissez un nom pour voir chacune de ses routes et chacun de ses
prix. **Exporter en CSV** donne le mois dans un fichier pour tableur. Les mois passés restent disponibles.

Quand vos modèles ont [des prix](plugins/traffic.md#token-prices), le tableau **Modèles** montre les tokens que chacun a lus et écrits, et ce
qu'ils ont coûté. Un budget donné à chaque utilisateur a une ligne pour chacun, le plus proche de sa fin en premier.

### Changer le JSON d'une API

Le formulaire du plugin [`data-mapper`](plugins/transformation.md#data-mapper) essaie votre filtre pendant que vous l'écrivez. Collez un
exemple du JSON qui arrive : le résultat s'affiche à côté, ou la place de l'erreur. L'exemple n'est pas enregistré.

<!-- screenshot: mapper | Un filtre qui raccourcit une commande, avec un exemple et son résultat -->

## Offrir une API aux agents IA

Sur la page d'un service, choisissez **Exposer en MCP**, puis donnez le document OpenAPI de votre API. Chaque opération
devient un outil.

<!-- screenshot: agents | Les outils de l'API catalog : les deux opérations de lecture sont choisies -->

Seules les opérations de lecture sont choisies. **Tableau ou fiche** ajoute une [interface](ai-gateway.md#mcp-apps) à la
réponse. La page suivante donne l'adresse et la configuration à copier dans votre agent. Voyez
[AI Gateway et MCP](ai-gateway.md#exposer-une-api-en-un-clic).

## Tout changer d'un coup

**Configuration** montre tout le workspace dans un fichier YAML, le même qu'avec `soaigctl`. Copiez-le pour le garder dans
Git, ou modifiez-le sur place.

<!-- screenshot: configuration | Le fichier du workspace, et la liste des changements avant leur application -->

1. Modifiez le fichier, ou collez-en un autre. Le portail le vérifie pendant que vous tapez : chaque erreur donne sa ligne,
   et un clic vous y amène.
2. Choisissez **Voir les changements**. Rien n'est encore appliqué.
3. Lisez la liste : ce qui est créé, modifié et supprimé.
4. Choisissez **Appliquer ces changements**.

Un objet retiré d'une section est supprimé. Une section retirée en entier reste telle quelle.

### Comparer deux workspaces

Pour voir ce qui diffère entre la production et la préproduction, ouvrez **Configuration**, choisissez **Comparer**, puis
l'autre workspace. La page montre ce qui n'existe que dans l'un des deux, et chaque réglage qui diffère. Elle ne change
rien. Envoyez son adresse à une personne qui peut lire les deux workspaces : elle voit la même comparaison.

Le type, le responsable, les certificats ajoutés, les alertes et la page de statut ne sont pas comparés.

## Workspaces

Un workspace a ses propres services, routes, consumers et plugins, pour une équipe ou un environnement. Choisissez
la roue dentée à côté de la liste des workspaces pour en créer un. Seul un workspace vide peut être supprimé.

La route d'un workspace peut prendre le trafic d'un autre, si les deux utilisent le même hôte et le même chemin. Pour
l'éviter, un administrateur ouvre le workspace, puis son onglet **Domaines**, et choisit ce qu'il sert :

- **Tout le trafic** : une route sans hôte répond sur tous les domaines, sauf ceux des autres workspaces.
- **Domaines précis** : une route sans hôte répond sur tous ceux-ci. Les autres workspaces ne peuvent plus les utiliser.

Le formulaire d'une route montre les domaines de son workspace. Voyez
[réserver des hôtes à un workspace](admin-api.md#reserver-des-hotes-a-un-workspace).

Dans l'onglet **Certificats**, un administrateur ajoute les certificats de ces domaines, ou active les **Certificats automatiques**
pour les obtenir auprès de Let's Encrypt. La page dit quand chacun expire, et pourquoi l'un d'eux n'a pas pu être obtenu. Voyez
[donner un certificat à un workspace](admin-api.md#donner-un-certificat-a-un-workspace).

<!-- screenshot: certificates | Les certificats d'un workspace : les hôtes de chacun, et sa date d'expiration -->

L'onglet **Plugins autorisés** limite ce qu'une équipe peut utiliser. Sans choix, tous les plugins sont autorisés.
Un plugin utilisé ne peut pas quitter la liste : supprimez-le d'abord du workspace.

<!-- screenshot: workspace | Les plugins qu'un workspace peut utiliser -->

### Distinguer la production du reste

Un nouveau workspace a un type : **Production** ou **Hors production**. Le menu montre le type du workspace ouvert, et les listes
mettent la production à part. Pour le changer, ou pour en donner un à un workspace plus ancien, un administrateur ouvre son onglet
**Type**.

C'est une étiquette : elle ne change ni le trafic ni les droits. Pour séparer les gateways de production, donnez-leur
[leur propre cluster](deployment.md#separer-les-projets).

### Choisir qui contacter

Dans l'onglet **Responsable**, un administrateur choisit un des utilisateurs. Toutes les personnes qui lisent le workspace voient alors son
nom, avec un bouton qui ouvre un e-mail pour lui écrire. Soaig n'envoie rien de lui-même.

<!-- screenshot: manager | Le responsable d'un workspace, avec le bouton pour lui écrire sous le titre -->

C'est un contact, pas un droit : pour que cette personne puisse modifier le workspace, [donnez-lui un rôle](#utilisateurs-et-roles).

### Publier une page de statut

L'onglet **Page de statut** ouvre une page publique avec l'état des services que vous choisissez. Vos clients ont besoin de son lien, et
d'aucun compte.

<!-- screenshot: status-page | La page de statut d'un workspace : son lien, son titre et les services qu'elle montre -->

Elle demande `SOAIG_MONITORING=on` sur le control plane. Lisez [ce qu'elle montre, et comment l'ouvrir au
public](monitoring.md#publier-une-page-de-statut).

## Recevoir les problèmes par e-mail

La page **Alertes par email** choisit qui reçoit un e-mail quand un problème commence et quand il se termine, pour tous les workspaces et
pour le control plane. L'onglet du même nom, sur la page d'un workspace, le fait pour ce workspace, et ses éditeurs peuvent s'en servir.

<!-- screenshot: alerts | Les alertes par e-mail : une adresse, et les problèmes qui méritent un e-mail -->

Le serveur qui envoie les e-mails se règle [sur le control plane](monitoring.md#recevoir-un-e-mail).

## Installer un plugin

La page **Marketplace** liste les plugins de la [marketplace](marketplace.md) et ceux que vous avez installés. Choisissez **Installer**,
puis une version : les gateways la chargent en quelques secondes, sans redémarrer. **Changer de version** permet aussi de revenir à une
version plus ancienne.
Quand une version plus récente fonctionne avec votre Soaig, le bouton devient **Mettre à jour**.
Les boutons au-dessus de la liste gardent une seule catégorie. **En savoir plus sur** ouvre la description d'un plugin, avec l'adresse où signaler un problème.

<!-- screenshot: marketplace | La marketplace : les plugins à installer, avec leur version et leur éditeur -->

!!! warning "Mettez d'abord toutes les gateways à jour"
    Une gateway plus ancienne que la 0.6.0 ne connaît pas les plugins installés, et refuse une configuration qui en utilise.

**Envoyer un plugin** installe [l'un des vôtres](marketplace.md#essayer-votre-propre-plugin), à partir d'un fichier. Une icône
d'avertissement le suit dans tout le portail, car personne ne l'a certifié.

## Voir les réglages actifs

La page **Paramètres** montre ce que le control plane et chaque gateway ont lu dans leurs [variables `SOAIG_`](settings.md) au démarrage.
Choisissez un programme en haut, ou ne gardez que ce qui diffère des valeurs par défaut. Les secrets ne sont jamais montrés.

<!-- screenshot: settings | Les réglages du control plane : leur valeur, et ceux qui diffèrent du défaut -->

Pour en changer un, relancez le programme avec la nouvelle valeur. **Copier en JSON** vous aide quand vous demandez de l'aide.

## Utilisateurs et rôles

Un administrateur crée un compte pour chaque personne dans **Utilisateurs** : un identifiant, un prénom, un nom, une
adresse e-mail et un mot de passe. La personne se connecte avec l'identifiant ou l'adresse, et peut changer le mot de
passe depuis son compte.

Pour vous passer de cette étape, choisissez **Laisser chacun créer son compte** sur la même page. Les personnes des
domaines e-mail que vous listez trouvent alors **Créer un compte** sur la page de connexion, et reçoivent leur propre
workspace. [Ce qu'il faut](admin-api.md#laisser-chacun-creer-son-compte).

Avec l'authentification unique, le prénom, le nom et l'adresse viennent du fournisseur d'identité, et sont relus à chaque
connexion.

La page d'un utilisateur a deux onglets : **Profil**, et **Rôle** pour ses droits.

<!-- screenshot: user | Le rôle d'un utilisateur : lecteur partout, éditeur dans deux workspaces -->

| Droit | Ce que la personne peut faire |
| --- | --- |
| Administrateur | Tout, y compris les utilisateurs et les workspaces |
| Éditeur | Changer la configuration d'un workspace |
| Lecteur | La lire. Les formulaires sont verrouillés |
| Aucun accès | Rien : le workspace n'apparaît pas |

**Tous les workspaces** donne un rôle général, dont les prochains workspaces héritent aussi. Le rôle choisi dans un workspace l'y
remplace : Lucas lit tout, et ne modifie que `production` et `staging`. **Aucun accès** ferme un workspace à quelqu'un qui voit les autres.

Les droits d'un compte qui vient du fournisseur d'identité sont ceux de ses groupes : la page les montre, sans les changer.
Supprimer un utilisateur ferme ses sessions et arrête ses jetons tout de suite.

## Votre compte

Votre nom, en haut de la page, ouvre votre compte. Vous y changez votre mot de passe, et vous y créez des jetons pour
`soaigctl`, vos scripts et vos agents.

<!-- screenshot: account | La page du compte, avec deux jetons personnels, ce qu'ils ouvrent et leur date de fin -->

Un jeton a tous vos droits, ou [ne fait que surveiller](monitoring.md#creer-un-jeton-qui-ne-fait-que-surveiller). Il a une date de
fin, à un an au plus. Comme une clé d'API, il ne s'affiche qu'une fois.

## Qui a changé quoi

**Journal d'audit** liste chaque changement, avec son auteur et sa date. Personne ne peut le modifier. Filtrez-le par
workspace, type, nom ou auteur : l'adresse de la page garde le filtre, et vous pouvez l'envoyer à un collègue.

<!-- screenshot: audit | Le journal d'audit du workspace, avec l'auteur de chaque changement -->

**Détails** montre les valeurs avant et après.

<!-- screenshot: change | Le détail d'un changement : un quota passe de 100 à 250 requêtes par seconde -->

Le bouton **Historique** de chaque objet ouvre le journal de cet objet seul.

## En cas de problème

| Ce que vous voyez | Que faire |
| --- | --- |
| La configuration n'est pas valide | Rien n'a été enregistré. Le message est à côté du champ à corriger |
| Supprimez d'abord le contenu du workspace | Retirez ses objets, par exemple avec des sections vides dans **Configuration** |
| Vous pouvez lire ce workspace, pas le modifier | Demandez le rôle d'éditeur à un administrateur |
| La session est terminée | Reconnectez-vous |
| Trop de mots de passe faux | Attendez une minute. Un administrateur peut donner un nouveau mot de passe sur la page de l'utilisateur |
| Aucune gateway pour l'instant | Choisissez **Ajouter une gateway**, sur la page **Flotte** |
| Plus personne ne peut se connecter | Lancez `soaig-control-plane admin-link` dans le conteneur du control plane, comme [la première fois](#se-connecter) |

Tout ce que fait le portail passe par l'[Admin API](admin-api.md). `SOAIG_PORTAL=off` sur le control plane désactive le
portail.
