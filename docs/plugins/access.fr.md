---
title: "Plugins d'accès : JWT, clés d'API et groupes"
description: "Reconnaître les clients de vos API avec Soaig : clés d'API, jetons, connexion avec OpenID Connect, puis droits par groupe."
---

# Plugins d'accès

Ils répondent à deux questions : qui appelle, et peut-il entrer ? `jwt`, `oidc` et `key-auth` reconnaissent le
[consumer](../docs.md#vocabulaire), le client de votre API. `acl` vérifie ses groupes.
`upstream-auth` fait l'inverse : il ouvre un service avec un compte que vos clients ne voient jamais. `webhook-signature`
vérifie qui envoie un webhook.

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
- Donnez `audiences`, sauf si vous donnez `resource`. Sans eux, un jeton que l'émetteur a fait pour une autre application ouvre cette API.
- `scopes` demande `resource`. Ensemble, ils permettent aux [applications IA de connecter les personnes](../connect-ai-apps.md).
- Le jeton arrive dans `Authorization: Bearer <jeton>`. Il doit avoir une date d'expiration.

| Réponse | Raison |
| --- | --- |
| 401 `unauthorized` | Pas de jeton, ou un jeton expiré, mal signé ou d'un autre émetteur |
| 403 `forbidden` | Le jeton est valide mais ne correspond à aucun consumer. `consumer_required: false` l'accepte |
| 503 `unavailable` | La gateway n'a jamais pu lire les clés de l'émetteur |

## oidc

<!-- plugin: oidc -->

À utiliser quand vous avez un fournisseur OpenID Connect, par exemple celui des comptes de votre entreprise. Vous donnez son
adresse, et la gateway y lit le reste. Elle vérifie les jetons que les applications envoient, connecte les personnes, ou fait
les deux.

### Vérifier les jetons d'une API

```yaml
plugins:
  - name: company
    plugin: oidc
    service: orders
    config:
      issuer: https://id.example.com/realms/main
      audiences: [orders]
```

Chaque requête a besoin de `Authorization: Bearer <jeton>`. `audiences` est obligatoire ici : sans lui, un jeton fait pour
n'importe quelle autre application ouvrirait cette API. Le claim `sub` doit être le `custom_id` d'un consumer, sauf avec
`consumer_required: false`.

### Connecter les personnes à une application web

```yaml
plugins:
  - name: company
    plugin: oidc
    service: back-office
    config:
      issuer: https://id.example.com/realms/main
      client_id: back-office
      secret: sso
      redirect_uri: https://app.example.com/oidc/callback
      logout_path: /oidc/logout
      consumer_required: false
      required_claims: { groups: [finance] }
      claim_headers: { X-User-Email: email }
```

1. Chez le fournisseur, créez une application avec un mot de passe et le flux par code. Enregistrez-y `redirect_uri`.
2. Sur la gateway, mettez ce mot de passe dans le fichier `SOAIG_SECRETS_DIR/<workspace>/sso`.
3. Vérifiez qu'une route avec ce plugin reçoit `/oidc/callback` et `/oidc/logout`. La gateway y répond elle-même.

Une personne sans session va chez le fournisseur, puis revient à la page demandée. Ici, seul le groupe `finance` entre, et
l'application lit l'adresse e-mail dans `X-User-Email`. La gateway retire cet en-tête de ce qu'un client envoie.

La session est dans un cookie chiffré, qui n'arrive jamais à votre service. Les gateways ne stockent rien. Après 8 heures par
défaut, la personne repasse par le fournisseur. Quelqu'un qui quitte l'entreprise garde une session ouverte jusque-là.

### Réglages d'oidc

<!-- settings: oidc -->

| Réponse | Raison |
| --- | --- |
| 302 | Une page est demandée sans session : le navigateur va chez le fournisseur |
| 401 `unauthorized` | Pas de jeton valide, ou un script qui appelle sans session |
| 403 `forbidden` | Les claims ne contiennent pas les valeurs exigées, ou ne correspondent à aucun consumer |
| 503 `unavailable` | Le fournisseur ne répond pas, ou `issuer` n'est pas exactement le nom qu'il se donne |

- Quand le fournisseur est en panne, les sessions ouvertes et les clés connues marchent encore.
- Le service reçoit des claims de la personne, jamais son jeton d'accès.
- Avec `consumer_required: false`, une personne n'a pas de consumer. `rate-limiting` et `token-budget` se servent alors de
  l'adresse IP : tous ceux qui partagent l'adresse d'une entreprise ont le même quota et le même budget.
- Les certificats clients et les assertions signées ne sont pas pris en charge.
- Ne mettez pas `oidc` et `jwt` sur la même route. Gardez `jwt` pour un émetteur qui n'est pas un fournisseur OpenID Connect, et
  pour [connecter des applications IA](../connect-ai-apps.md).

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
- [`fluent-bit`](observability.md#fluent-bit) masque la clé, quel que soit le nom de l'en-tête.

## webhook-signature

<!-- plugin: webhook-signature -->

Tout le monde peut appeler l'adresse d'un webhook. Seul le fournisseur peut signer son corps, avec le secret qu'il partage avec vous. Le
plugin n'est pas dans l'image de la gateway : [installez-le depuis la marketplace](../marketplace.md), avec la version 0.10.0 ou une plus
récente.

```yaml
plugins:
  - name: from-github
    plugin: webhook-signature
    route: github
    config:
      provider: github
      secret: github-webhook
```

<!-- settings: webhook-signature -->

Utilisez une route par fournisseur. Sur chaque gateway, écrivez le secret dans le fichier `<workspace>/github-webhook` du dossier
`SOAIG_SECRETS_DIR`. Pour le changer, remplacez le fichier : la gateway le relit en moins de 10 secondes.

| `provider` | En-tête vérifié | Où trouver le secret |
| --- | --- | --- |
| `github` | `X-Hub-Signature-256` | Le champ **Secret** du webhook, que vous choisissez |
| `stripe` | `Stripe-Signature` | Le secret de signature de l'endpoint, avec son `whsec_` |
| `slack` | `X-Slack-Signature` | Le **Signing Secret** de l'application |

| Réponse | Raison |
| --- | --- |
| 401 `unauthorized` | Pas de signature, une fausse, ou une trop ancienne |
| 413 `request_too_large` | Le corps dépasse la limite du service |
| 503 `webhook_secret_unavailable` | La gateway n'a pas le secret |

- **L'horloge de la gateway doit être juste** pour Stripe et Slack : ils signent l'heure, et un webhook est refusé après `max_age` secondes.
- **GitHub ne signe pas l'heure** : une personne qui enregistre un webhook peut le renvoyer.
- **Aucun ne signe le chemin ni les autres en-têtes**, comme `X-GitHub-Event`. Donnez à chaque webhook son propre secret.
- Un webhook n'a pas de consumer : [`rate-limiting`](traffic.md#rate-limiting) le compte par adresse.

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
