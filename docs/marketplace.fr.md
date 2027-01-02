---
title: "Marketplace de plugins pour API Gateway"
description: "Installez un plugin de Soaig sur toutes les gateways depuis le portail, sans redémarrage : un catalogue signé, sur GitHub. La communauté arrive avec la v1.0."
---

# Marketplace

La marketplace est un catalogue de plugins, dans un [dépôt Git](https://github.com/soaig-org/soaig-marketplace). Depuis la version 0.6.0, un
administrateur installe un plugin depuis ce catalogue sur toutes les gateways, sans redémarrage et sans construire d'image.

À partir de la version 0.12.0, l'image de la gateway n'a que 14 plugins : `acl`, `correlation-id`, `cors`, `http-log`, `ip-restriction`, `jwt`,
`key-auth`, `mock`, `prometheus`, `rate-limiting`, `redirect`, `request-size-limiting`, `request-transformer` et `response-transformer`. Tous les
autres viennent de la marketplace. L'image reste légère, et vous n'installez que ce que vous utilisez.

!!! note "Prévu : ouverture à la communauté avec la v1.0"
    Le catalogue n'a que des plugins officiels pour l'instant. Il attend que l'interface des plugins soit stable, pour qu'une mise à jour de
    Soaig ne casse pas les plugins de la communauté.

## Installer un plugin

Mettez d'abord le control plane et **toutes les gateways** en 0.6.0 : une gateway plus ancienne refuse une configuration qui utilise un
plugin installé. Ouvrez ensuite la page [**Marketplace**](portal.md#installer-un-plugin) du portail, ou utilisez
l'[Admin API](admin-api.md) :

```bash
curl -X PUT http://localhost:8001/v1/installed-plugins/mock \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d '{}'
```

- **La version la plus récente qui fonctionne avec votre Soaig** est installée. Ajoutez `"version"` pour en choisir une autre, même plus
  ancienne.
- **Seul le control plane a besoin d'Internet.** Il télécharge le paquet, vérifie sa signature et le donne aux gateways, qui la vérifient
  de nouveau.
- **Le plugin installé remplace celui de l'image** qui porte le même nom. Il ne fait rien tant qu'un workspace, un service ou une route ne
  l'utilise pas.
- **Un plugin peut demander un Soaig plus récent.** `waf` et `data-mapper` demandent la 0.7.0. `geoip` et les versions les plus
  récentes de `response-cache` et `llm-cache` demandent la 0.8.0. `oidc`, `siem`, `semantic-cache` et les versions les plus récentes de
  `pricing` et `token-budget` demandent la 0.9.0. `tool-acl`, `secret-mask`, `webhook-signature`, `request-validator` et `csp` demandent la
  0.10.0. `scheduler` demande la 0.11.0. Mettez toutes les gateways à jour avant d'en installer un.
- **`waf` et `data-mapper` apportent leur moteur** dans leur paquet, pour amd64 et arm64. Vous mettez donc aussi le moteur à jour sans
  nouvelle image.
- **Rien ne se met à jour sans vous.** Après une mise à jour de Soaig, regardez aussi les versions de vos plugins.
- **Un changement qui casserait une configuration est refusé**, et rien ne change.

`DELETE` sur la même adresse désinstalle le plugin : les gateways reprennent celui de leur image, si elle en a un. Un plugin qui
n'existerait plus est gardé tant qu'une configuration ou la liste d'un workspace le nomme.

## Installer les plugins qu'une mise à jour retire { #installer-les-plugins-manquants }

La mise à jour vers la 0.12.0 retire 23 plugins de l'image. Si vous en utilisez un, installez-le **avant** la mise à jour : les gateways
gardent alors les mêmes plugins, quelle que soit leur image.

Avec le `soaigctl` de la nouvelle version, listez les plugins que vous utilisez et que son image n'a pas, puis installez-les :

```bash
export SOAIG_ADMIN_URL=https://soaig.example.com SOAIG_ADMIN_TOKEN=…
soaigctl plugin missing
soaigctl plugin missing --install
```

Si vous avez commencé par la mise à jour, rien n'est perdu. La page **Marketplace** du portail liste ce qui manque, avec un bouton qui
installe tout, et la même commande fonctionne. D'ici là, une gateway en place garde sa configuration précédente, mais une nouvelle n'en a
pas et répond 503.

## Sans accès à Internet

Sur une machine qui a accès à Internet, copiez les plugins qu'il vous faut, ou tous si vous n'en nommez aucun. Les signatures sont
vérifiées :

```bash
soaigctl plugin download --output marketplace waf geoip
```

Portez ensuite le dossier dans votre réseau :

- **Avec un control plane**, montez-le sur lui et donnez son chemin dans `SOAIG_MARKETPLACE`. Vous installez les plugins depuis le portail,
  comme d'habitude.
- **[Sans control plane](deployment.md#sans-control-plane)**, `soaigctl plugin install --from marketplace waf` met un plugin dans
  `/etc/soaig/plugins`, ou dans le dossier de `--dir`. Faites-le dans une image construite à partir de la nôtre ou dans un volume, puis
  nommez le plugin sur la gateway : `SOAIG_PLUGINS=bundled,waf`. Avec un accès à Internet, retirez `--from`.

## Essayer votre propre plugin

Depuis la version 0.9.0, un administrateur peut aussi envoyer un plugin sous forme de fichier, sans catalogue :

1. Écrivez-le à partir du [modèle](https://github.com/soaig-org/soaig-plugin-template), puis lancez `tools/pack.sh`. La commande fabrique
   une archive `.tar.gz` avec un seul dossier, qui porte le nom du plugin.
2. Sur les gateways qui l'essaient, ajoutez `uploaded` à `SOAIG_PLUGINS` : `bundled,installed,uploaded`. Les autres gateways le refusent.
3. Sur la page **Marketplace** du portail, cliquez sur **Envoyer un plugin**. Choisissez le fichier, puis les workspaces qui peuvent
   l'utiliser. La fenêtre dit quelles gateways l'acceptent.

Après une modification, cliquez sur **Remplacer** et envoyez le nouveau fichier, même avec la même version. Les gateways le chargent sans
redémarrer. L'[Admin API](admin-api.md) fait la même chose :

```bash
curl -X POST "http://localhost:8001/v1/installed-plugins?workspace=staging" \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -H "Content-Type: application/gzip" \
  --data-binary @translator-0.1.0.tar.gz
```

- **Une icône d'avertissement suit ce plugin** partout dans le portail, car personne ne l'a certifié. Le journal d'audit garde qui a envoyé
  quel fichier.
- **Il lui faut un nom à lui**, pas celui d'un plugin officiel ou installé.
- **Il est écrit en Lua seulement** : une archive avec un programme est refusée.

!!! warning "Personne n'a vérifié ce code"
    Il voit tout le trafic de la gateway, et un plugin qui ne se termine jamais bloque toute la gateway, avec tous ses workspaces.
    Essayez-le sur un [cluster](deployment.md#separer-les-projets) à part. Sur une gateway avec `uploaded`, toute personne qui prend le contrôle du
    control plane peut exécuter du code : ne l'ajoutez pas là où personne n'essaie de plugins.

    Une gateway qui refuse le plugin garde sa configuration précédente tant qu'une de ses routes l'utilise. Retirez le plugin des routes
    avant d'enlever `uploaded`.

## Utiliser un autre catalogue

| Réglage | Ce qu'il fait |
| --- | --- |
| `SOAIG_MARKETPLACE` | Sur le control plane : l'adresse de votre propre catalogue, ou un dossier qui le contient avec ses paquets, pour un réseau sans Internet. `off` n'installe rien |
| `SOAIG_MARKETPLACE_KEYS` | Sur le control plane et sur toutes les gateways : des fichiers avec les clés publiques des autres marketplaces auxquelles vous faites confiance |

!!! warning "Donnez d'abord la clé à toutes les gateways"
    Une gateway qui n'a pas la clé refuse toute nouvelle configuration dès qu'un tel plugin est installé. Toute personne qui a la clé privée
    peut exécuter du code dans vos gateways.

## Ajouter votre plugin

La marketplace s'ouvre à la communauté avec la v1.0. Le code d'un plugin reste dans le dépôt de son auteur, qui en garde la propriété et la
maintenance. Voici comment cela se passera :

1. **Écrivez-le** : créez un dépôt public depuis
   [soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template), avec des tests et une licence.
2. **Proposez-le** : ouvrez une pull request qui ajoute quelques lignes à `plugins.yaml`.
3. **Contrôles** : le paquet est construit depuis votre commit, et ses tests sont lancés.
4. **Relecture** : un mainteneur lit le code de chaque version, pas seulement de la première.
5. **Publication** : la marketplace signe le paquet et l'ajoute au catalogue.

```yaml
plugins:
  - name: hello
    repository: https://github.com/you/soaig-plugin-hello
    path: plugin
    license: Apache-2.0
    versions:
      - version: 0.1.0
        commit: "3f1c0de5b7a94e2286d0c1f8a97b3e5d4c6f7081"
```

Le commit est exact. Si vous modifiez votre dépôt, rien ne change pour les utilisateurs sans une nouvelle pull
request. Le [guide de la marketplace](https://github.com/soaig-org/soaig-marketplace/blob/main/CONTRIBUTING.md), en
anglais, détaille chaque étape et ce que la relecture refuse.

## Officiel ou communauté

| Niveau | Contrôle | Où vit le code | Pour en installer un |
| --- | --- | --- | --- |
| Officiel | Écrit et testé par l'équipe Soaig | Dépôts de `soaig-org` | Rien à faire |
| Communauté | Contrôles automatiques, puis un mainteneur lit chaque version | Dépôt de l'auteur | L'exploitant de la gateway accepte les plugins de la communauté |

!!! warning "Plugins de tiers"
    Soaig n'est pas responsable du code d'un plugin tiers, qui voit tout le trafic de la gateway. Ne
    l'installez que si vous faites confiance à son auteur.

La relecture réduit le risque, elle ne le supprime pas. Pour des données sensibles, préférez un cluster de gateways sans
plugin tiers.
