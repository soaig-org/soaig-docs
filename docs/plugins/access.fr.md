---
title: "Plugins d'accès : JWT, clés d'API et groupes"
description: "Reconnaître les clients de vos API avec Soaig : clés d'API, jetons signés d'un fournisseur d'identité, puis droits par groupe."
---

# Plugins d'accès

Ils répondent à deux questions : qui appelle, et peut-il entrer ? `jwt` et `key-auth` reconnaissent le
[consumer](../docs.md#vocabulaire), le client de votre API. `acl` vérifie ses groupes.
`upstream-auth` fait l'inverse : il ouvre un service avec un compte que vos clients ne voient jamais.

## jwt

<!-- plugin: jwt -->

À utiliser quand vos utilisateurs ont déjà un compte chez un fournisseur d'identité. La gateway vérifie chaque jeton avec les
clés publiques de l'émetteur, qu'elle relit toutes les dix minutes. Quand l'émetteur ne répond pas, les clés connues restent
utilisées.

```yaml
plugins:
  - name: staff
    plugin: jwt
    service: orders
    config:
      issuer: https://login.example.com
      jwks_uri: https://login.example.com/keys
      audiences: [orders]
```

<!-- settings: jwt -->

- Donnez `jwks_uri` ou `public_key`, pas les deux.
- `scopes` demande `resource`. Ensemble, ils permettent aux [applications IA de connecter les personnes](../connect-ai-apps.md).
- Le jeton arrive dans `Authorization: Bearer <jeton>`. Il doit avoir une date d'expiration.

| Réponse | Raison |
| --- | --- |
| 401 `unauthorized` | Pas de jeton, ou un jeton expiré, mal signé ou d'un autre émetteur |
| 403 `forbidden` | Le jeton est valide mais ne correspond à aucun consumer. `consumer_required: false` l'accepte |
| 503 `unavailable` | La gateway n'a jamais pu lire les clés de l'émetteur |

## key-auth

<!-- plugin: key-auth -->

Le moyen le plus simple de reconnaître une application ou un partenaire. `soaigctl key` génère une clé et son hash. Seul le
hash va dans la configuration : personne ne peut y lire la clé.

```yaml
plugins:
  - name: clients
    plugin: key-auth
    service: orders
```

<!-- settings: key-auth -->

| Réponse | Raison |
| --- | --- |
| 401 `unauthorized` | Pas de clé, ou une clé inconnue ou expirée |

### Choisir l'en-tête de la clé

Les clients envoient leur clé dans `X-API-Key`, sauf si vous donnez d'autres noms :

```yaml
plugins:
  - name: clients
    plugin: key-auth
    service: orders
    config:
      header_names: [X-Client-Key, Authorization]
```

- Votre liste remplace celle par défaut : ajoutez-y `X-API-Key` si des clients l'utilisent encore.
- La gateway lit le premier en-tête de la liste qui est présent. Si sa clé est fausse, elle n'essaie pas le suivant.
- Avec `Authorization`, `Bearer <clé>` et la clé seule sont acceptés.
- Le plugin s'applique à un service, à une route ou à tout le workspace : chaque API peut donc avoir son en-tête.
- Si vous utilisez [`fluent-bit`](observability.md#fluent-bit), ajoutez votre en-tête à son réglage `hide`.

## acl

<!-- plugin: acl -->

À ajouter à `jwt` ou à `key-auth`, sur une route réservée à certains clients. Les groupes sont dans les réglages de chaque
consumer.

```yaml
plugins:
  - name: partners-only
    plugin: acl
    route: orders
    config:
      allow: [partners]
```

<!-- settings: acl -->

Au moins un des deux est obligatoire.

| Réponse | Raison |
| --- | --- |
| 403 `forbidden` | Le consumer n'est pas dans le bon groupe, ou aucun plugin n'a reconnu de consumer |

## upstream-auth

<!-- plugin: upstream-auth -->

Vos clients gardent leur clé Soaig pour utiliser un SaaS, et ne voient jamais son compte.

```yaml
plugins:
  - name: crm-account
    plugin: upstream-auth
    service: crm
    config:
      secret: crm
      oauth2:
        token_url: https://login.crm.example.com/oauth/token
        client_id: soaig
        scopes: [contacts.read]
```

<!-- settings: upstream-auth -->

La gateway renouvelle le jeton OAuth avant son expiration. Ajoutez [`key-auth`](#key-auth) ou [`jwt`](#jwt) sur le même
service : sans lui, toute personne qui atteint la route utilise votre compte. Rattachez le plugin à un consumer pour lui
donner un autre compte.

Les cookies ne passent dans aucun sens : une session ouverte avec votre compte marcherait sans la gateway. Un compte par
personne, avec son consentement, n'est pas pris en charge.
