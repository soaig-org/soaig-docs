---
title: "Connecter ChatGPT, Claude et Gemini"
description: "Ouvrez votre API dans ChatGPT, Claude, Gemini, VS Code ou Microsoft 365 Copilot avec Soaig : ce que chacun accepte, et les étapes."
---

# Connecter ChatGPT, Claude et Gemini

Une API que Soaig [expose en MCP](ai-gateway.md#exposer-une-api-en-un-clic) a une adresse, comme
`https://mcp.example.com/catalog/mcp`. Vous donnez cette adresse à chaque application de chat. L'application appelle
alors vos outils, et affiche l'[interface](ai-gateway.md#mcp-apps) de ceux qui en ont une.

## Ce que chaque application accepte

| Application | Interface | Sans clé | Clé Soaig | Pour qui |
| --- | --- | --- | --- | --- |
| [ChatGPT](#chatgpt) | Oui, sur le web | Oui | Non | Business, Enterprise et Edu. Pro, pour les outils qui lisent |
| [Claude](#claude) | Oui | Oui | Certaines organisations, en bêta | Toutes les offres |
| [Gemini Enterprise](#gemini-enterprise) | Oui, sur le web | Oui | Non | Offres Enterprise, si Google autorise votre projet |
| [Application Gemini](#application-gemini) | Non documenté | Non documenté | Non | Comptes personnels d'adultes aux États-Unis |
| [VS Code](#vs-code) | Oui, expérimental | Oui | Oui | Utilisateurs de Copilot |
| [Microsoft 365 Copilot](#microsoft-365-copilot) | Oui | Pour développer seulement | Non | Développeurs d'agents |

!!! note "D'où viennent ces informations"
    De la documentation de chaque application, lue le 22 décembre 2026. Ces produits changent souvent. Nous avons essayé
    l'interface de Soaig avec les bibliothèques officielles de MCP, pas encore dans ces applications.

!!! warning "Les données privées doivent attendre OAuth"
    La plupart de ces applications connectent les personnes par OAuth, que Soaig ne leur offre pas encore. D'ici là, ne
    les connectez qu'à des données que tout le monde peut lire. Pour le reste, utilisez une application qui envoie une
    clé, comme VS Code.

## Préparer la gateway

### 1. N'ouvrir que ce qui est public

Une adresse sans clé est ouverte à tout Internet, et **toute sa route** avec elle, pas seulement ses outils : les
requêtes qui écrivent aussi. Donnez à ces applications leur propre route, vers une API ou une partie d'API publique et
en lecture seule :

```yaml
format: soaig/v1

services:
  - name: catalog
    host: catalog.internal
    port: 8080
    path: /public # the only part of the API that this route opens

routes:
  - name: catalog
    service: catalog
    hosts: [mcp.example.com]
    paths: [/catalog]

plugins:
  - name: catalog-limit
    plugin: rate-limiting
    route: catalog
    config:
      by: route
      limits:
        - { window: minute, limit: 300 }
  - name: catalog-mcp
    plugin: mcp
    route: catalog
    config:
      tools:
        - name: listProducts
          description: Lists the products on sale, with their price and their stock.
          path: /products
          view: data
```

`path` laisse le reste de l'API hors d'atteinte. La limite se compte pour la route, car les utilisateurs d'une
application de chat peuvent tous arriver des mêmes adresses.

### 2. La rendre joignable en HTTPS

Les applications appellent la gateway depuis leurs propres serveurs. Il leur faut un nom public, un certificat d'une
autorité reconnue avec sa chaîne complète, et le port 443. Donnez le [certificat](operations.md#https) à Soaig, qui
écoute sur le port 8443, ou à votre répartiteur de charge.

### 3. Vérifier l'adresse

Depuis un ordinateur hors de votre réseau :

```bash
curl https://mcp.example.com/catalog/mcp -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

La réponse contient `listProducts`. La partie `"resourceUri":"ui:\/\/soaig\/data"` dit que l'outil a une interface.

## Connecter chaque application

Les noms des menus sont donnés en anglais, comme dans la documentation des applications.

### ChatGPT

Sur le web :

1. Ouvrez [Plugins](https://chatgpt.com/plugins), choisissez **+**, puis **Add custom MCP server**.
2. Donnez un nom, et l'adresse dans **Server URL**.
3. Pour l'authentification, choisissez **No authentication**.
4. Acceptez l'avertissement, choisissez **Create as a plugin**, puis installez-le.
5. Dans une nouvelle conversation, tapez `@`, choisissez le plugin et demandez : « Montre-moi les produits en vente ».

En entreprise, un administrateur le publie ensuite pour les autres. OpenAI documente
[les étapes](https://developers.openai.com/api/docs/guides/developer-mode) et
[les offres](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt).

### Claude

1. Ouvrez [**Customize > Connectors**](https://claude.ai/customize/connectors) et choisissez **Add custom connector**.
   Avec une offre Team ou Enterprise, un propriétaire le fait dans **Organization settings > Connectors**, avec
   **Add > Custom**.
2. Donnez l'adresse dans **MCP server URL**.
3. Si Claude demande l'authentification, choisissez **No sign-in**.
4. Choisissez **Add**. Dans une conversation, **+ > Connectors** l'active.

Si le formulaire a une partie **Request headers**, votre organisation peut envoyer une clé : choisissez `x-api-key` et
collez une clé Soaig. Tous ceux qui utilisent le connecteur la partagent. Voir la
[documentation de Claude](https://claude.com/docs/connectors/custom/add-unlisted).

### Gemini Enterprise

Un administrateur s'en charge, dans la console Google Cloud :

1. Dans **Gemini Enterprise > Apps**, ouvrez votre application, puis **Connected Data Stores > New data store**.
2. Cherchez **Custom MCP Server** et choisissez **Add MCP server**.
3. Choisissez **No authentication** et donnez l'adresse.
4. Dans **Actions**, choisissez **Reload custom actions**, sélectionnez les outils, puis **Enable actions**.
5. Dans **Configurations > Feature Management**, activez **Enable MCP Apps**.

Google documente [la connexion](https://docs.cloud.google.com/gemini/enterprise/docs/connectors/custom-mcp-server/set-up-custom-mcp-server)
et [les interfaces](https://docs.cloud.google.com/gemini-enterprise/client/enterprise/admin/configure-mcp-apps).

### Application Gemini

Sur un ordinateur, sur [gemini.google.com](https://gemini.google.com) : **Settings > Connected Apps > Add a custom
app**, puis l'adresse. Google ne dit pas si un serveur sans connexion est accepté, ni si l'interface s'affiche. Voir
[son aide](https://support.google.com/gemini/answer/17209137).

### VS Code

VS Code sait envoyer une clé : il peut donc aussi utiliser une route privée. Écrivez `.mcp.json` à la racine de votre
projet, et mettez la clé dans la variable `SOAIG_KEY` de votre environnement, jamais dans le fichier :

```json
{
  "mcpServers": {
    "orders": {
      "type": "http",
      "url": "https://gateway.example.com/orders/mcp",
      "headers": { "X-API-Key": "${SOAIG_KEY}" }
    }
  }
}
```

Voir la [référence de VS Code](https://code.visualstudio.com/docs/agents/reference/mcp-configuration).

### Microsoft 365 Copilot

Copilot accède à un serveur MCP par un agent, qu'un développeur construit avec Microsoft 365 Agents Toolkit. Sans
connexion des personnes, c'est réservé au développement. Voir la
[documentation de Microsoft](https://learn.microsoft.com/en-gb/plugins/plugin-mcp-apps).

## Qui écrit l'interface

Personne, aujourd'hui : Soaig la fournit. Une seule page affiche la réponse de tout outil qui a `view: data`, en tableau
ou en fiche. Dans MCP Apps en général, le développeur du serveur écrit une page web pour chaque besoin. Attacher
[la vôtre](ai-gateway.md#vos-propres-interfaces) à un outil est prévu.

## Quand quelque chose manque

| Ce que vous voyez | Ce qu'il faut vérifier |
| --- | --- |
| L'application ne se connecte pas | L'adresse se termine par `/mcp`, et la commande ci-dessus répond hors de votre réseau |
| Erreur 401 | La route demande une clé que l'application n'envoie pas |
| Du texte à la place d'un tableau | L'outil a `view: data`, et l'application affiche les interfaces |
| Un nouvel outil ou une nouvelle interface n'apparaît pas | Beaucoup d'applications gardent la liste des outils : actualisez-la dans leurs réglages |
