---
title: "API Gateway security by design : chiffrement, mTLS"
description: "La sécurité dès la conception : TLS 1.3 et mTLS entre les composants, clés post-quantiques, configuration et images signées. Et les limites."
---

# Security by design

Une gateway voit tout le trafic de vos API. Sa protection fait partie de l'architecture dès la conception, et le chiffrement vient en
premier.

<!-- diagram: encryption -->

## Le chiffrement, liaison par liaison

| Liaison | Chiffrement | Qui prouve son identité |
| --- | --- | --- |
| Gateway et control plane | **Toujours actif** : TLS 1.3 seulement. Aucun réglage ne le désactive | Les deux, avec un certificat (mTLS). Dans Kubernetes, un pod peut utiliser son compte à la place |
| Clients et gateway | TLS 1.3 ou 1.2, dès que vous [donnez un certificat](operations.md#https). 1.0 et 1.1 sont toujours refusés | La gateway, avec votre certificat. Vos clients aussi, avec le [TLS mutuel](operations.md#tls-mutuel-mtls) |
| Gateway et vos API | TLS 1.3 ou 1.2, avec `protocol: https` | Votre API. Un certificat non valide est refusé, et aucun réglage ne désactive ce contrôle. La gateway aussi, avec le [TLS mutuel](operations.md#tls-mutuel-mtls) |
| Gateway et Redis | TLS avec une adresse en `rediss://` | Redis, avec son certificat |
| Control plane et PostgreSQL | TLS, avec `sslmode=verify-full` dans l'adresse | PostgreSQL, avec son certificat |

L'Admin API et le portail parlent HTTP sans chiffrement : [placez un proxy TLS devant](deployment.md). Pour les programmes,
[`SOAIG_ADMIN_TLS_LISTEN`](settings.md#pour-demarrer) ouvre un second port en HTTPS, avec le certificat que les gateways vérifient.

### Des certificats qui se renouvellent tout seuls

- **Entre les gateways et le control plane**, chaque certificat est [renouvelé à la moitié de sa vie](deployment.md#avec-des-fichiers-plutot-que-des-jetons),
  sans redémarrage.
- **Pour vos clients**, Soaig peut obtenir les certificats auprès de [Let's Encrypt](admin-api.md#lets-encrypt) et les renouveler à temps.
- **Avant qu'un certificat expire**, la [surveillance](monitoring.md) vous prévient.

### Un échange de clés post-quantique

Un attaquant peut enregistrer votre trafic aujourd'hui, et le déchiffrer le jour où un ordinateur quantique le permettra. En TLS 1.3, Soaig
convient des clés avec `X25519MLKEM768`, qui joint un échange habituel à un autre conçu pour résister à ces ordinateurs. Il n'y a rien à
régler : les clients récents l'utilisent, et les autres gardent l'échange habituel.

Il protège aussi la liaison entre la gateway et le control plane. Les certificats eux-mêmes gardent les signatures habituelles.

Pour le voir sur votre gateway, avec OpenSSL 3.5 ou plus récent :

```bash
openssl s_client -connect api.example.com:443 < /dev/null | grep group
```

```text
Negotiated TLS1.3 group: X25519MLKEM768
```

### Des chiffrements modernes seulement

Chaque chiffrement accepté des clients a la confidentialité persistante : une clé privée volée demain n'ouvre pas le trafic d'aujourd'hui. La
gateway ne démarre pas avec un chiffrement plus faible. Vous pouvez [n'accepter que TLS 1.3, ou choisir les
chiffrements](operations.md#versions-et-chiffrements-tls).

## Un intrus ne va pas loin

- **Des plans séparés** : les gateways exposées à Internet ne servent jamais l'Admin API.
- **Les gateways appellent, on ne les appelle pas** : chacune ouvre sa connexion vers le control plane.
- **Configuration signée** : une gateway refuse une configuration dont la signature n'est pas valide, même venue de son control plane.
  Vous pouvez [changer la clé de signature](deployment.md#changer-la-cle-de-signature) pendant que les gateways servent. Les plugins installés
  ont leur propre signature.
- **Gateways volées refusées** : une fois son certificat [révoqué](deployment.md#refuser-une-gateway-volee), une gateway est coupée en moins
  de 20 secondes.
- **Projets séparés** : les gateways d'un [cluster](deployment.md#separer-les-projets) ne reçoivent que ses workspaces. Un administrateur
  peut [réserver des hôtes](admin-api.md#reserver-des-hotes-a-un-workspace) à un workspace.
- **Pas de root** : les conteneurs tournent sans les droits root, et acceptent un système de fichiers en lecture seule. Le [chart
  Helm](deployment.md#dans-le-cluster-kubernetes-du-projet) le règle pour vous.

## Les secrets restent secrets

- **Les clés privées sont chiffrées** : celles des [certificats d'un workspace](admin-api.md#donner-un-certificat-a-un-workspace) sont dans la
  base avec AES-256-GCM. La clé qui les ouvre est un fichier gardé à part : une copie volée de la base n'en révèle aucune. Aucune réponse de
  l'Admin API ne les donne.
- **Ou elles ne quittent jamais la gateway**, quand vous donnez vos certificats [en fichiers](operations.md#https).
- **Les clés des fournisseurs LLM et des comptes SaaS y restent aussi** : ce sont des fichiers de la gateway, jamais dans la configuration.
- **Seules des empreintes sont gardées** pour les clés d'API, les jetons et les mots de passe. Un jeton n'est montré qu'une fois, et son
  préfixe `soaig_` permet aux outils de le repérer dans un dépôt.

## Chacun à sa place

- **Des rôles** : chacun lit ou change seulement [ses workspaces](admin-api.md). Un droit retiré l'est tout de suite.
- **Vos comptes** : on peut se connecter avec [OpenID Connect](admin-api.md#authentification-unique), ou avec un mot de passe et
  [un second facteur](admin-api.md#double-authentification).
- **Journal d'audit** : chaque changement de configuration est gardé avec son auteur. L'API ne peut ni le modifier ni l'effacer.

## Les attaques s'arrêtent à la porte

Un [pare-feu applicatif](waf.md) avec les règles de l'OWASP, des [bannissements](plugins/security.md#ban), des
[quotas](plugins/traffic.md#rate-limiting) et un mode [sous attaque](plugins/security.md#under-attack). Ce sont des plugins : vous choisissez
où ils agissent.

## Du code à vos serveurs

- **Images signées**, avec cosign, publiées avec la liste de ce qu'elles contiennent (SBOM) et la preuve de leur origine.
  [Lisez le SBOM en une commande](ciso.md#savoir-de-quoi-le-logiciel-est-fait).
- **Analysées chaque jour** : on cherche dans les images publiées les vulnérabilités critiques et élevées qui ont une correction.
- **Contrôlées à chaque changement** : vulnérabilités connues du code Go, nouvelles dépendances, et secrets oubliés dans un commit.
- **Open source** : chacun peut lire [le code](https://github.com/soaig-org/soaig-core) et les
  [raisons de chaque choix](https://github.com/soaig-org/soaig-core/tree/main/docs/adr), en anglais.

## Limites connues

**Pas d'audit externe.** Aucun tiers n'a audité Soaig, et il n'est pas prêt pour la production avant la version 1.0.

**Les secrets dans la configuration.** Un secret écrit dans les réglages d'un plugin, comme un en-tête `Authorization`
pour `http-log`, est gardé tel quel. Toute personne qui peut lire la configuration peut le lire. Donnez à ces secrets le
moins de droits possible. Plus tard, une configuration pointera vers un coffre à la place.

**Le dossier du control plane est précieux.** Il contient la clé qui crée des gateways et celle qui ouvre les clés privées des workspaces.
Protégez-le, et gardez-en une copie en lieu sûr.

**Les workspaces partagent les routes.** Tant qu'un administrateur n'a pas
[réservé des hôtes à un workspace](admin-api.md#reserver-des-hotes-a-un-workspace), un `editor` peut créer une route qui
prend le trafic d'un autre sur les mêmes gateways. Donnez une liste d'hôtes à chaque workspace, ou placez les projets dans
des [clusters](deployment.md#separer-les-projets).

**Les plugins ne sont pas isolés.**
LuaJIT n'isole pas la mémoire des plugins entre eux. Un environnement restreint évite les accidents, pas
le code hostile : un plugin chargé dans la gateway doit être de confiance.

**Le port d'état n'a pas de mot de passe.** Le port 8100 de la gateway donne son état et ses métriques : gardez-le sur un réseau privé.

## Signaler une vulnérabilité

N'ouvrez pas d'issue publique. Utilisez le
[signalement privé de soaig-core](https://github.com/soaig-org/soaig-core/security/advisories/new) sur GitHub.
