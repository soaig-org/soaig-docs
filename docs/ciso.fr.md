---
title: "API Gateway : les réponses pour un RSSI"
description: "Souveraineté, SBOM, bonnes pratiques de l'ANSSI, journaux, correctifs : ce que Soaig fait par défaut, ce qui se règle, et ce qui est prévu."
---

# Pour les RSSI

Vous devez dire oui ou non à Soaig. Voici ce qu'un responsable de la sécurité demande d'habitude, et la réponse pour chaque point :
ce qui est en place **par défaut**, ce qui est **à régler** par vous, et ce qui est **prévu**.

!!! warning "Pas pour la production avant la version 1.0"
    D'ici là, essayez Soaig et dites-nous ce qui manque. Aucun tiers ne l'a audité, et il n'a ni certification ni qualification de sécurité.

<div class="soaig-facts" markdown>
<div markdown="span">**Chez vous** [aucun service de Soaig](#garder-la-maitrise-de-ses-donnees) entre vos clients et vos API</div>
<div markdown="span">**Un SBOM** dans chaque image, [à lire en une commande](#savoir-de-quoi-le-logiciel-est-fait)</div>
<div markdown="span">**Sans Internet** [un réseau fermé](#travailler-dans-un-reseau-ferme) suffit, pare-feu compris</div>
<div markdown="span">**Un WAF** [règles de l'OWASP et les vôtres](#arreter-les-attaques)</div>
<div markdown="span">**Badge OpenSSF** [bonnes pratiques, niveau « passing »](#juger-la-facon-de-developper)</div>
<div markdown="span">**Open source** sous licence Apache 2.0, [sans édition payante](#pouvoir-partir)</div>
</div>

## Garder la maîtrise de ses données

*« Où vont nos données, et de qui dépendons-nous ? »*

Soaig est un logiciel que vous installez sur vos serveurs, dans le pays et chez l'hébergeur de votre choix. Ce n'est pas un service : le
trafic, les clés et les journaux ne passent pas par nous.

- **Par défaut** : pas de compte à ouvrir chez nous, pas de clé de licence, pas de mesure d'usage. Une gateway n'appelle que vos API et ce que
  vous réglez. Le control plane demande à GitHub, une fois par jour, s'il existe une version plus récente. Cette requête ne dit rien de votre
  installation, mais GitHub voit l'adresse d'où elle part.
- **À régler** : `SOAIG_UPDATE_CHECK=off` arrête cette requête.

### Ce qui dépend d'un tiers

Le code, les images et ce site sont chez GitHub, une entreprise américaine. D'autres services sont facultatifs. On peut se passer de chacun
pour faire tourner Soaig :

| Tiers | Quand | Comment s'en passer |
| --- | --- | --- |
| GitHub, pour les images | À l'installation et aux mises à jour | [Copiez-les](#travailler-dans-un-reseau-ferme) dans votre registre |
| GitHub, pour les plugins | Quand un administrateur en installe un | Un dossier sur votre réseau, avec `SOAIG_MARKETPLACE`. Les signatures y sont vérifiées aussi |
| GitHub, pour les nouvelles versions | Une fois par jour | `SOAIG_UPDATE_CHECK=off` |
| Let's Encrypt, aux États-Unis | Seulement si un workspace demande des certificats automatiques | [Vos certificats](admin-api.md#votre-certificat), ou votre autorité ACME avec `SOAIG_ACME_DIRECTORY` |
| AbuseIPDB, aux États-Unis | Seulement si vous l'activez dans [`ban`](plugins/security.md#ban) | Rien à faire : l'option est éteinte par défaut |
| Fournisseurs de LLM | Seulement avec la [LLM Gateway](ai-gateway.md#llm-gateway) | Mistral, une entreprise française, ou vos propres modèles avec Ollama |
| Pays des adresses | Jamais | Rien à faire : [`geoip`](plugins/security.md#geoip) lit un fichier sur la gateway |

Votre autorité ACME doit accepter un compte sans identifiant fourni à l'avance : Soaig ne sait pas encore en présenter un.

### Travailler dans un réseau fermé

Nous avons lancé Soaig 0.12.0 sur un réseau sans aucun accès à Internet : la gateway a pris sa configuration, et le pare-feu, installé depuis
un dossier, a bloqué une attaque.

Sur une machine qui a accès à Internet, copiez les images dans votre registre, puis les plugins dans un dossier :

```bash
for image in soaig-gateway soaig-control-plane; do
  docker buildx imagetools create --tag registry.example.com/$image:0.12.0 \
    ghcr.io/soaig-org/$image:0.12.0
done
soaigctl plugin download --output marketplace --soaig 0.12.0 waf siem ban
```

La copie garde l'empreinte de l'image et son SBOM. [Vérifiez la signature](#verifier-lorigine) avant de copier : elle reste dans le registre
d'origine. Donnez ensuite le dossier au control plane :

```bash
SOAIG_MARKETPLACE=/etc/soaig/marketplace
SOAIG_UPDATE_CHECK=off
```

## Savoir de quoi le logiciel est fait

*« Sommes-nous touchés par la faille publiée ce matin ? »*

Chaque image publiée contient son **SBOM**, la liste de ses composants avec leur version, au format SPDX. Une commande le lit, sans lancer
l'image :

```bash
docker buildx imagetools inspect ghcr.io/soaig-org/soaig-gateway:0.12.0 \
  --format '{{ json (index .SBOM "linux/amd64").SPDX }}' > soaig-gateway.spdx.json
```

Faites de même avec `soaig-control-plane`, et avec `linux/arm64`. Donnez le fichier à votre outil d'analyse, ou affichez la liste :

```bash
jq -r '.packages[] | "\(.name) \(.versionInfo)"' soaig-gateway.spdx.json
```

- **Par défaut** : le SBOM liste les paquets du système, nginx, OpenSSL et les modules Go. Les images publiées sont analysées chaque jour, à
  la recherche de failles critiques et élevées qui ont une correction.
- **Ce qu'il ne liste pas** : les bibliothèques JavaScript du portail, et les bibliothèques d'OpenResty comme LuaJIT et PCRE2. Elles sont dans
  [`THIRD_PARTY.md`](https://github.com/soaig-org/soaig-core/blob/main/THIRD_PARTY.md), sans leur version.
- **Prévu** : un SBOM qui les contient, un SBOM pour chaque paquet de plugin, et les fichiers à télécharger avec chaque version.

### Vérifier l'origine

Chaque image est signée au moment de sa publication, sans clé à garder. Avec [cosign](https://github.com/sigstore/cosign) 3 :

```bash
cosign verify ghcr.io/soaig-org/soaig-gateway:0.12.0 \
  --certificate-identity https://github.com/soaig-org/soaig-core/.github/workflows/release.yml@refs/tags/v0.12.0 \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com
```

La commande échoue si l'image ne vient pas de la publication de cette version. L'image contient aussi la preuve de sa construction, au format
SLSA. Les plugins ont leur [propre signature](marketplace.md), que le control plane et chaque gateway vérifient.

## Suivre les bonnes pratiques de l'ANSSI

*« Est-ce que cela respecte les guides de l'ANSSI ? »*

Nous avons comparé le code de la 0.12.0 aux guides publiés par l'agence. Cette lecture est la nôtre : ce n'est ni un audit, ni une
certification, ni un avis de l'ANSSI.

| Guide | Par défaut | À régler | Prévu |
| --- | --- | --- | --- |
| [TLS](https://messervices.cyber.gouv.fr/documents-guides/anssi-guide-recommandations_de_securite_relatives_a_tls-v1.2.pdf) | TLS 1.3 et 1.2 seulement, confidentialité persistante, pas de 0-RTT | Un certificat, et TLS 1.3 seul si vos clients le permettent | L'ordre des chiffrements choisi par la gateway |
| [Mécanismes cryptographiques](https://messervices.cyber.gouv.fr/documents-guides/anssi-guide-mecanismes-crypto-3.00.pdf) | AES-256-GCM pour les clés gardées, échange de clés hybride post-quantique | Des certificats avec des clés de 384 bits, ou RSA de 3072 bits | Des clés internes de 384 bits, comme le demande l'[avis de décembre 2026](https://cyber.gouv.fr/actualites/courbes-elliptiques-et-transition-post-quantique/) |
| Authentification et mots de passe | 12 caractères au moins, 15 pour les administrateurs, refus des mots de passe courants, cinq essais par minute et par compte, [un second facteur](admin-api.md#double-authentification) | | |
| [OpenID Connect](https://messervices.cyber.gouv.fr/documents-guides/anssi-guide-recommandations_pour_la_securisation_de_la_mise_en_oeuvre_du_protocole_openid_connect-v1.0.pdf) | Code d'autorisation, `state`, `nonce` et PKCE | [Votre fournisseur d'identité](admin-api.md#authentification-unique) | |
| Administration sécurisée | Comptes individuels, rôles, ports séparés, pas de connexion en HTTP depuis une autre machine, fin des sessions inutilisées | HTTPS, adresses autorisées, réseau dédié | |
| [Journalisation](https://messervices.cyber.gouv.fr/documents-guides/anssi-guide-recommandations_securite_architecture_systeme_journalisation.pdf) | Journaux en JSON, une ligne par connexion, chaque changement gardé un an avec son auteur | [L'envoi à votre SIEM](siem.md), une autre durée de conservation | |
| [Conteneurs Docker](https://messervices.cyber.gouv.fr/documents-guides/docker_fiche_technique.pdf) | Sans root, images de base fixées par empreinte. Dans notre fichier Compose : [lecture seule, sans capacité, avec des limites](#durcir-linstallation) | Des limites adaptées à votre trafic | |

## Arrêter les attaques

*« Y a-t-il un pare-feu applicatif, et pouvons-nous écrire nos règles ? »*

Le [WAF](waf.md) de Soaig est un plugin officiel. Il s'exécute dans vos gateways : aucune requête ne part chez un tiers pour être inspectée.

- **Par défaut** : rien n'est inspecté tant que vous n'avez pas activé le plugin.
- **À régler** : un administrateur l'installe depuis la [marketplace](marketplace.md), puis l'active sur les routes à protéger. Il applique
  l'[OWASP Core Rule Set](https://coreruleset.org) : injections SQL, scripts, commandes cachées, scanners. Il commence par détecter, puis
  bloque quand vous le décidez. Vous réglez sa sévérité et ignorez une règle qui gêne une requête sans danger.
- **Vos propres règles** : à la main, dans le portail ou en YAML, à côté de celles de l'OWASP. Une règle porte sur le chemin, un paramètre, un
  en-tête, un cookie, le corps, la méthode ou l'adresse du client, avec [plusieurs
  conditions](plugins/security.md#combiner-plusieurs-conditions) si besoin.

Une règle peut par exemple couvrir une faille d'une de vos API en attendant sa correction, ou réserver une partie de l'API à votre réseau :

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      mode: block
      rules:
        - name: admin-outside-the-office
          conditions:
            - { field: REQUEST_FILENAME, operator: starts_with, values: [/admin] }
            - field: CLIENT_IP
              operator: in_range
              values: [10.0.0.0/8]
              not: true
```

Une adresse hors de `10.0.0.0/8` reçoit alors un `403` sur `/admin`. Chaque attaque trouvée va dans les journaux, dans la page Sécurité du
portail, et dans votre SIEM si vous l'avez branché. [`ban`](plugins/security.md#ban) bloque une adresse qui insiste.

Le WAF ne lit ni les réponses de vos API, ni les messages d'un WebSocket, ni les appels gRPC. [Ses limites et son
coût](waf.md#ce-quil-ne-fait-pas).

## Limiter qui administre

*« Qui peut changer la configuration, et comment retire-t-on un accès ? »*

- **Par défaut** : chacun a son compte et un rôle par workspace. Un droit retiré l'est tout de suite, et une session dure 12 heures au plus, ou
  se termine après 30 minutes sans activité. Ceux qui ont un mot de passe donnent aussi un
  [second facteur](admin-api.md#double-authentification).
- **À régler** : la connexion avec [votre fournisseur d'identité](admin-api.md#authentification-unique), et d'autres durées de session. `SOAIG_ADMIN_ALLOWED_IPS` limite les adresses qui peuvent joindre
  l'administration. Ne définissez pas `SOAIG_ADMIN_TOKEN` : il a tous les droits et ne désigne personne.
- **Si vous mettez à jour** : une installation créée avant la 0.13.0 garde ses anciennes règles. La [page de mise à jour](operations.md#mettre-a-jour)
  dit comment obtenir les nouvelles.

## Voir ce qui se passe

*« Mon SOC verra-t-il une attaque, et saura-t-il qui a changé quoi ? »*

- **Par défaut** : la gateway écrit une ligne en JSON par requête. Le journal d'audit garde l'auteur de chaque changement, avant et après.
  L'API ne peut ni le modifier ni l'effacer.
- **À régler** : [l'envoi à votre SIEM](siem.md), au format OCSF : attaques, accès refusés, connexions réussies ou non, changements. Ces
  événements n'ont jamais de corps, de paramètre ni de clé.
- **À vous** : la conservation des journaux des conteneurs, dans votre outil de collecte.

Pour votre registre RGPD, voici les données personnelles que Soaig garde :

| Où | Quoi | Combien de temps |
| --- | --- | --- |
| Journal d'accès de la gateway | Adresse du client, méthode, hôte, chemin sans paramètres, nom du consumer | Selon votre collecte. `SOAIG_ACCESS_LOG=off` l'arrête |
| Page Sécurité du portail | Adresse des clients dont une requête était suspecte | Un jour |
| Base du control plane | Nom, e-mail et rôles des personnes qui administrent | Jusqu'à la suppression du compte |
| Journal d'audit | Auteur de chaque changement | Un an, ou la durée que vous choisissez |

Un chemin peut contenir une donnée personnelle si votre API en met une dans ses adresses. Avant un modèle d'IA, le plugin
[`secret-mask`](plugins/ai.md#secret-mask) remplace les e-mails, les clés et les numéros de carte.

## Contenir une intrusion

*« Si un élément est compromis, que devient le reste ? »*

- **Par défaut** : les gateways exposées ne servent jamais l'administration. Elles refusent une configuration ou un plugin de la marketplace
  dont la signature n'est pas valide, même venus du control plane. Une gateway volée est [coupée](deployment.md#refuser-une-gateway-volee) en
  moins de 20 secondes.
- **À régler** : des [clusters](deployment.md#separer-les-projets) séparés pour les projets qui ne doivent rien partager, et des
  [hôtes réservés](admin-api.md#reserver-des-hotes-a-un-workspace) à chaque workspace.

[Security by design](security.md) détaille chaque protection, et ses [limites connues](security.md#limites-connues). Les flux et les ports à
ouvrir sont dans l'[architecture](architecture.md#les-connexions-a-ouvrir).

## Durcir l'installation

*« Que faut-il vérifier avant d'ouvrir la gateway ? »*

Les conteneurs tournent sans root, et l'image du control plane n'a pas de shell. Le [fichier Compose](compose.yaml) du
[démarrage rapide](getting-started.md) leur donne un système de fichiers en lecture seule, aucune capacité, aucun moyen de gagner des
privilèges, et des limites de mémoire et de processus. Ajustez ces limites à [votre trafic](sizing.md). Dans Kubernetes, le
[chart Helm](deployment.md#installer-le-chart) met aussi la lecture seule et retire les capacités. Vérifiez ensuite :

| Point | Réglage |
| --- | --- |
| Seuls les ports 8000 et 8443 sont ouverts à Internet | [Connexions à ouvrir](architecture.md#les-connexions-a-ouvrir) |
| L'administration passe par HTTPS, sur un réseau privé | Un proxy TLS, ou `SOAIG_ADMIN_TLS_LISTEN` |
| La base est chiffrée en transit | `sslmode=verify-full` dans `SOAIG_DATABASE_URL` |
| Redis aussi, si vous l'utilisez | Une adresse en `rediss://` |
| Le pare-feu bloque | [`waf`](waf.md) en mode `block`, après un temps en mode `detect` |
| Les clés du control plane sont protégées et sauvegardées | [Son dossier](security.md#limites-connues), avec la base |
| Personne n'essaie de plugin non signé | `SOAIG_PLUGINS` sans `uploaded`, sa valeur par défaut |

## Corriger les failles

*« Que se passe-t-il quand une faille est trouvée ? »*

- **Signaler** : par le [formulaire privé](https://github.com/soaig-org/soaig-core/security/advisories/new) de GitHub, jamais dans une issue.
- **Nos objectifs**, qui ne sont pas un engagement contractuel : une première réponse en 3 jours ouvrés, la gravité évaluée en 10 jours
  ouvrés, et une correction en 30 jours pour une faille critique ou élevée.
- **Versions suivies** : avant la 1.0, seule la dernière version reçoit des correctifs. Prévoyez donc de
  [mettre à jour](operations.md#mettre-a-jour) souvent.
- **Être prévenu** : le portail annonce les nouvelles versions. Dans un réseau fermé, suivez
  [celles de soaig-core](https://github.com/soaig-org/soaig-core/releases).

## Juger la façon de développer

*« Le projet suit-il des pratiques reconnues ? »*

L'[OpenSSF](https://openssf.org), la fondation pour la sécurité de l'open source, propose deux mesures publiques. Les liens montrent leur état
du jour :

- **[Badge OpenSSF Best Practices](https://www.bestpractices.dev/projects/18928)** : niveau « passing », le premier des trois, depuis le
  28 décembre 2026. Le projet répond lui-même à la liste des critères, et ses réponses sont publiques.
- **[OpenSSF Scorecard](https://scorecard.dev/viewer/?uri=github.com/soaig-org/soaig-core)** : 6,9 sur 10 le 31 décembre 2026, une note
  calculée par un outil. Elle est maximale pour les dépendances fixées, les droits des automatisations et l'absence de faille connue. Le
  projet perd surtout des points parce qu'il est récent, que personne d'autre que son mainteneur ne relit les changements, et que ses versions
  n'ont pas de signature jointe sur GitHub.

Ces mesures portent sur [soaig-core](https://github.com/soaig-org/soaig-core), le dépôt de la gateway et du control plane. Elles ne remplacent
pas un audit.

## Pouvoir partir

*« Et si le projet s'arrête, ou si nous changeons d'avis ? »*

- **Le code est à vous aussi** : tout est sous licence Apache 2.0, sans édition payante. Vous pouvez le garder, le modifier et le reconstruire.
- **Vos données aussi** : la configuration d'un workspace s'écrit dans [un fichier YAML](portal.md#tout-changer-dun-coup), et le reste est dans
  votre PostgreSQL. Les clés d'API y sont sous forme d'empreintes : on ne peut pas les relire.
- **Une panne n'arrête pas tout** : une gateway continue de servir quand le control plane ou la base s'arrête.
- **Le projet est jeune** : il a [un seul mainteneur](https://github.com/soaig-org/.github/blob/main/GOVERNANCE.md), et aucun contrat de
  support n'existe.

## Répondre à la réglementation

*« Est-ce conforme à NIS 2 et au RGPD ? »*

Ces textes s'appliquent à votre organisation, pas à un logiciel. Aucun produit ne vous rend conforme. Soaig vous aide sur quelques points :

| Votre obligation | Ce que Soaig apporte |
| --- | --- |
| Maîtriser les accès | Comptes, rôles, second facteur, connexion unique |
| Détecter et signaler un incident | Attaques et connexions envoyées à votre SIEM |
| Maîtriser vos fournisseurs | SBOM, signatures, code ouvert, fonctionnement sans Internet |
| Chiffrer | TLS vers les clients et vos API, mTLS entre gateway et control plane |
| Assurer la continuité | Gateways autonomes, [sauvegarde et restauration](getting-started.md#sur-un-serveur) |

## Une question sans réponse ici ?

Dites-nous ce qui vous empêcherait de dire oui, dans une [issue](https://github.com/soaig-org/soaig-docs/issues). Pour une faille, utilisez le
formulaire privé.
