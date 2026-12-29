---
title: "Plugins d'observabilité : métriques, traces"
description: "Voir ce qui passe par Soaig : identifiants, traces OpenTelemetry, métriques Prometheus, journaux d'accès et échanges complets."
---

# Plugins d'observabilité

Ils disent ce qui est arrivé à chaque requête, et n'en refusent jamais. Chacun est optionnel : la page
[Intégrations](../integrations.md) montre comment les relier à vos outils.

## correlation-id

<!-- plugin: correlation-id -->

Quand une requête traverse plusieurs services, le même identifiant dans tous leurs journaux permet de la suivre. Votre API le
reçoit dans l'en-tête, et le client le récupère.

```yaml
plugins:
  - name: request-id
    plugin: correlation-id
```

<!-- settings: correlation-id -->

L'identifiant d'un client est bien formé avec 128 caractères au plus, parmi les lettres, les chiffres et `-`, `_`, `.`, `:`.
Tout autre est remplacé.

## opentelemetry

<!-- plugin: opentelemetry -->

Chaque requête donne un span, avec sa route, son consumer, son statut et le temps passé dans votre API. Votre API reçoit
l'en-tête `traceparent` : ses propres spans rejoignent la même trace.

```yaml
plugins:
  - name: traces
    plugin: opentelemetry
    config:
      endpoint: http://collector:4318/v1/traces
      sampling_ratio: 0.1
```

<!-- settings: opentelemetry -->

Pour un appel à un modèle, le span contient aussi le modèle et ses tokens, jamais les messages.

## fluent-bit

<!-- plugin: fluent-bit -->

À utiliser pour garder des échanges complets, pour un audit ou pour comprendre une erreur. Pour le journal d'accès seul,
`http-log` suffit.

```yaml
plugins:
  - name: exchanges
    plugin: fluent-bit
    route: orders
    config:
      url: http://fluent-bit:9880/soaig
```

<!-- settings: fluent-bit -->

!!! warning "Les corps partent tels quels"
    Les secrets courants des en-têtes et des paramètres sont masqués, comme `Authorization`, `Cookie` ou `X-API-Key`.
    Ceux où `key-auth` trouve une clé et où `upstream-auth` place un secret le sont aussi, quel que soit leur nom.
    Les corps ne sont pas modifiés : ils peuvent contenir des mots de passe et des données personnelles. Retirez
    `request_body` et `response_body` de `include` là où cela compte.

Les entrées partent après la réponse. Quand Fluent Bit est lent ou en panne, chaque worker de la gateway garde jusqu'à
10 000 entrées ou 32 Mo, pendant cinq minutes, et les envoie à son retour. Les autres sont abandonnées et comptées dans
`soaig_queue_dropped_total` : votre trafic n'attend jamais.

### Garder les entrées quand Fluent Bit plante

Une fois l'entrée reçue, c'est à Fluent Bit de ne pas la perdre. Par défaut, il garde les entrées en mémoire. Un arrêt normal ne perd rien,
mais un plantage peut en perdre : dans notre test, un `kill` a perdu 61 entrées sur 7 200. Activez son stockage sur disque, et donnez un
volume à ce dossier :

```yaml
service:
  storage.path: /var/lib/fluent-bit
pipeline:
  inputs:
    - name: http
      port: 9880
      storage.type: filesystem
```

Avec ce stockage, deux `kill` n'ont perdu aucune des 3 600 entrées. Laissez son option `storage.checksum` éteinte, comme elle l'est par
défaut : avec elle, un test du même genre a perdu 81 entrées sur 3 600.

## http-log

<!-- plugin: http-log -->

Une entrée contient la date, le client, la méthode, le chemin, le statut, les tailles, les durées, la route et le consumer.
Elle ne contient ni en-têtes ni paramètres d'URL, où peuvent se trouver des secrets.

```yaml
plugins:
  - name: access-log
    plugin: http-log
    config:
      url: https://logs.example.com/soaig
```

<!-- settings: http-log -->

## prometheus

<!-- plugin: prometheus -->

Prometheus lit les métriques sur `/metrics`, au port d'état de la gateway.

```yaml
plugins:
  - name: metrics
    plugin: prometheus
```

<!-- settings: prometheus -->

| Métrique | Ce qu'elle mesure |
| --- | --- |
| `soaig_http_requests_total` | Requêtes, par route et par statut |
| `soaig_http_request_duration_seconds` | Temps total pour servir une requête |
| `soaig_http_upstream_duration_seconds` | Temps passé à attendre votre API |
| `soaig_http_fallbacks_total` | Pannes d'un fournisseur qu'[un autre a remplacé](../ai-gateway.md#quand-un-fournisseur-est-en-panne), par statut |
| `soaig_llm_tokens_total` | Tokens, par route, par modèle et par type |
| `soaig_llm_first_chunk_seconds` | Temps avant la première partie du flux d'un modèle |
