---
title: "Plugins de sécurité : adresses et WAF"
description: "Protéger vos API avec Soaig : autoriser ou refuser des adresses, puis détecter et bloquer les attaques avec les règles de l'OWASP."
---

# Plugins de sécurité

Ils arrêtent ce qui ne doit jamais atteindre votre API : une adresse indésirable, ou une attaque. Pour reconnaître vos
clients, voyez les [plugins d'accès](access.md).

## ip-restriction

<!-- plugin: ip-restriction -->

À utiliser pour n'ouvrir une API qu'à vos bureaux ou aux serveurs d'un partenaire.

```yaml
plugins:
  - name: offices
    plugin: ip-restriction
    service: orders
    config:
      allow: [192.0.2.7, 10.0.0.0/8]
```

<!-- settings: ip-restriction -->

Au moins un des deux est obligatoire. IPv4 et IPv6 sont acceptés. Derrière un répartiteur de charge, réglez d'abord
`SOAIG_TRUSTED_PROXIES`, voir [Exploiter Soaig](../operations.md#derriere-un-repartiteur-de-charge) : sans lui, tous les
clients ont l'adresse du répartiteur.

| Réponse | Raison |
| --- | --- |
| 403 `forbidden` | L'adresse est dans `deny`, ou n'est pas dans `allow` |

## waf

<!-- plugin: waf -->

Il reconnaît des attaques comme les injections SQL et les scripts. Les règles sont celles de
l'[OWASP Core Rule Set](https://coreruleset.org), exécutées par [Coraza](https://coraza.io) dans l'image de la gateway. Il
n'y a rien d'autre à installer.

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      mode: detect
```

<!-- settings: waf -->

| Réponse | Raison |
| --- | --- |
| 403 `request_blocked` | Le score de la requête a atteint le seuil `threshold` |
| 400 `bad_request` | Le corps n'est pas ce que dit son type, comme un JSON qui ne se termine pas |
| 413 `request_too_large` | Le corps dépasse `max_body_size`, ou contient plus de 1000 valeurs. `on_large_body: pass` l'accepte |
| 503 `waf_unavailable` | Le moteur n'a pas répondu à temps. `on_failure: pass` laisse passer la requête |

Avec `detect`, la gateway ne refuse rien.

### L'activer sans rien casser

Commencez par `detect` et ouvrez la page **Sécurité** du [portail](../portal.md#lire-ce-que-trouve-le-waf). Quand une requête
sans danger est prise pour une attaque, ignorez la règle depuis cette page, puis passez à `block`. Les journaux de la gateway
donnent aussi le numéro de la règle et le champ, pour écrire l'exception vous-même :

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      mode: block
      exceptions:
        - { rule: 942100, field: "ARGS:json.items.*.note" }
```

### Ajouter vos propres règles

Les règles de l'OWASP ne changent qu'avec l'image de la gateway. Ajoutez les vôtres à côté, dans le portail ou en YAML :

```yaml
plugins:
  - name: firewall
    plugin: waf
    route: orders
    config:
      rules:
        - { name: scanner, field: "REQUEST_HEADERS:user-agent", pattern: "(?i)sqlmap|nikto" }
        - { name: links, field: "ARGS:json.items.*.note", pattern: "https?://", score: 3 }
```

Une règle ajoute son `score` à celui des règles de l'OWASP quand son `pattern`, une
[expression régulière](https://pkg.go.dev/regexp/syntax), se trouve dans le `field` :

| Champ | Ce qu'il contient |
| --- | --- |
| `ARGS` | Tous les paramètres de l'URL et du corps. `ARGS:comment` est l'un d'eux, et ceux d'un corps JSON commencent par `json.` |
| `REQUEST_FILENAME` | Le chemin, décodé : `%20` est une espace |
| `QUERY_STRING` | Ce qui suit le `?`, comme le client l'a écrit |
| `REQUEST_HEADERS`, `REQUEST_COOKIES` | Tous les en-têtes ou cookies, ou un seul avec `:nom` |
| `XML` | Les textes et les attributs d'un corps XML |

### À quoi s'attendre

- Une inspection [prend du temps](../performance.md#limpact-du-waf), davantage avec un gros corps. Activez le plugin là où il
  est utile, et mesurez.
- Seuls le JSON, le XML et les formulaires sont acceptés au départ. Pour les autres types, comme le PDF, ajoutez l'exception
  `{ rule: 920420 }`.
- Les routes qui ont ce plugin partagent un seul moteur. Ajoutez-leur [`rate-limiting`](traffic.md#rate-limiting), et
  réduisez `max_body_size` au nécessaire : beaucoup de gros corps à la fois peuvent occuper tout le moteur.
- Si vous augmentez `max_body_size`, augmentez aussi `timeout`.
- Les règles lisent moins bien certains endroits : les attributs d'un document XML et le contenu d'un fichier envoyé.
- Les réponses de vos API ne sont pas inspectées. Pour un WebSocket, seule la requête qui ouvre la connexion l'est.
- Les prompts parlent souvent de code et de commandes, qui ressemblent à des attaques. Laissez de côté les routes de vos
  modèles.
- [`http-log`](observability.md#http-log) et [`fluent-bit`](observability.md#fluent-bit) envoient ce qui a été trouvé avec la
  requête. Les métriques `soaig_waf_requests_total` et `soaig_waf_duration_seconds` comptent les requêtes et leur temps
  d'inspection.
