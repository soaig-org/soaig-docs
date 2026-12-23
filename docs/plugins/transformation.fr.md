---
title: "Plugins de transformation : en-têtes, URL"
description: "Changer les en-têtes et les paramètres d'URL d'une requête, ou les en-têtes d'une réponse, sans modifier votre API."
---

# Plugins de transformation

Ils changent les en-têtes et les paramètres qui passent, sans modifier votre API. Les corps restent tels quels.

## request-transformer

<!-- plugin: request-transformer -->

À utiliser pour dire à votre API ce qu'elle attend, comme une version, ou pour retirer ce qu'elle ne doit pas recevoir.

```yaml
plugins:
  - name: orders-version
    plugin: request-transformer
    route: orders
    config:
      headers:
        set: { X-Api-Version: "2" }
      query:
        remove: [debug]
```

<!-- settings: request-transformer -->

`headers` ou `query` est obligatoire. Les valeurs sont fixes : elles ne peuvent pas venir de la requête.

## response-transformer

<!-- plugin: response-transformer -->

À utiliser pour cacher ce que votre serveur dit de lui-même, ou pour ajouter un en-tête de sécurité à chaque réponse.

```yaml
plugins:
  - name: safe-headers
    plugin: response-transformer
    service: orders
    config:
      headers:
        remove: [X-Powered-By]
        set: { X-Content-Type-Options: nosniff }
```

<!-- settings: response-transformer -->
