---
title: "Un WAF open source dans votre API Gateway"
description: "Le pare-feu applicatif de Soaig : les règles de l'OWASP, un moteur en Rust, les attaques dans le portail. Détecter, puis bloquer. Open source."
---

# Pare-feu applicatif (WAF)

Les attaques s'arrêtent avant d'atteindre vos API. Soaig lit chaque requête avec l'[OWASP Core Rule Set](https://coreruleset.org), exécuté
par un moteur en Rust. Les deux viennent avec le plugin `waf`, que vous installez une fois depuis la
[marketplace](marketplace.md#installer-un-plugin).

<!-- diagram: waf-engine -->

[L'activer](plugins/security.md#waf){ .md-button .md-button--primary }
[Voir les mesures](performance.md#limpact-du-waf){ .md-button }

## Ce qu'il trouve

- **Les injections SQL**, les scripts, et les commandes cachées dans une requête.
- **Les chemins qui remontent** vers les fichiers du serveur, comme `../../etc/passwd`.
- **Les scanners**, et les requêtes qui ne respectent pas HTTP.
- **Ce que vous ajoutez** : vos propres règles, sur un paramètre, un en-tête, un cookie ou le corps, avec
  [plusieurs conditions](plugins/security.md#combiner-plusieurs-conditions) si besoin.

Il lit l'adresse, les en-têtes, et les corps en JSON, en XML et en formulaire.

## L'essayer

Cette gateway protège httpbin.org. Elle ne demande que Docker. Le premier `docker run` installe le plugin depuis la
[marketplace](marketplace.md) dans un volume, le second démarre la gateway :

```bash
cat > soaig.yaml <<'EOF'
format: soaig/v1
services:
  - { name: httpbin, protocol: https, host: httpbin.org }
routes:
  - { name: httpbin, service: httpbin, paths: [/httpbin] }
plugins:
  - { name: firewall, plugin: waf, route: httpbin, config: { mode: block } }
EOF
docker run --rm --user root -v soaig-plugins:/etc/soaig/plugins --entrypoint soaigctl \
  ghcr.io/soaig-org/soaig-gateway:0.12.0 plugin install waf
docker run --rm -p 8000:8000 -e SOAIG_CONFIG=/soaig.yaml -e SOAIG_PLUGINS=bundled,waf \
  -v "$PWD/soaig.yaml:/soaig.yaml:ro" -v soaig-plugins:/etc/soaig/plugins:ro ghcr.io/soaig-org/soaig-gateway:0.12.0
```

Puis, dans un autre terminal, une requête habituelle et une attaque. La seconde reçoit un `403` :

```bash
curl -i "http://localhost:8000/httpbin/get?search=shoes"
curl -i "http://localhost:8000/httpbin/get?search=1%27%20OR%20%271%27=%271"
```

## Détecter, puis bloquer

1. **Détectez.** Par défaut, le pare-feu ne refuse rien. Il dit ce qu'il aurait refusé.
2. **Lisez.** Le portail montre les règles les plus touchées et les dernières requêtes suspectes. Ignorez une règle pour un champ
   inoffensif en deux clics.
3. **Bloquez.** Passez `mode` à `block` quand il ne reste que des attaques.

<!-- screenshot: attacks | Les attaques sur le catalogue : les règles les plus touchées, et les dernières requêtes suspectes -->

La valeur des champs ne quitte jamais la gateway. [Comment lire cette page](portal.md#lire-ce-que-trouve-le-waf).

## Rapide, et honnête sur son coût

Le moteur en Rust inspecte 4 à 11 fois plus de requêtes que celui de la version 0.4.0, sur un CPU.

| Sur un CPU | `GET` | `POST`, 10 objets JSON |
| --- | --- | --- |
| Requêtes inspectées par seconde, à pleine charge | 13 669 | 3 291 |
| Temps ajouté à une requête, à faible charge | 0,05 ms | 0,3 ms |

Un WAF coûte quand même du temps de calcul : à pleine charge, c'est une grande part de ce que la gateway fait sans lui. C'est pourquoi vous
l'activez [route par route](performance.md#ce-quil-faut-en-faire). Une route sans le plugin ne passe pas par le moteur, qui ne démarre que
si une route en a besoin.

Son moteur prend environ 70 Mo de mémoire au plus dans nos mesures, de 64 à 5 000 connexions.

## Avec les autres protections

| Pour arrêter | Utilisez |
| --- | --- |
| Une adresse qui attaque encore et encore | [`ban`](plugins/security.md#ban), sur l'avis d'AbuseIPDB si vous voulez |
| Les pays où vous n'avez aucun client | [`geoip`](plugins/security.md#geoip) |
| Trop de requêtes | Les [quotas](plugins/traffic.md#rate-limiting) et les [limites par adresse](plugins/traffic.md#connection-limiting) |
| Un flot venu de nombreuses adresses | Le mode [sous attaque](plugins/security.md#under-attack) |

## Ce qu'il ne fait pas

- Il ne lit pas les réponses de vos API, ni les messages d'un WebSocket, ni les appels gRPC.
- Il reconnaît des types d'attaques connus. Il ne remplace ni les mises à jour de vos logiciels, ni une relecture de votre code.
- Les routes de vos modèles d'IA se passent mieux de lui : les prompts ressemblent souvent à des attaques.

[Tous ses réglages, vos propres règles et ses limites](plugins/security.md#waf)
