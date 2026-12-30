---
title: "Dimensionner vos gateways : un calculateur"
description: "Combien de gateways Soaig, de CPU et de mémoire pour votre trafic : un calculateur fondé sur nos mesures, avec sa formule et ses limites."
---

# Dimensionner votre infrastructure

Donnez votre trafic, et le calculateur estime les gateways nécessaires. Il utilise nos propres mesures, listées
[plus bas](#les-mesures). **C'est une estimation, pas une promesse** : testez avec votre propre trafic.

<!-- diagram: sizing -->

Donnez à `SOAIG_WORKERS` le nombre de CPU de la gateway quand son conteneur a une limite.

## Trois valeurs à choisir avec soin

- **Vitesse d'un CPU.** Nous avons mesuré sur un Apple M5 Pro, et jamais sur un serveur courant ni sur un CPU de cloud. Les 50 % sont une
  supposition prudente, pas une mesure. Pour les remplacer, [lancez le même test](performance.md#refaire-la-mesure) sur votre serveur,
  prenez son résultat pour Soaig avec 100 routes et sans plugin, et divisez-le par <!-- abaques: reference -->.
- **Utilisation maximale des CPU.** À 90 %, un worker est [saturé](operations.md#surveiller-la-charge) et des requêtes attendent. 60 %
  laissent de la place pour une pointe imprévue.
- **Pointe.** Le trafic d'une journée n'est pas plat. Regardez vos propres courbes : dix fois la moyenne n'est qu'un point de départ.

## Avec HTTPS

Le chiffrement lui-même coûte peu. Ce qui coûte, c'est d'ouvrir une connexion : la poignée de main demande bien plus de travail qu'une
requête. Sur un CPU, notre gateway a servi <!-- abaques: tls-keep-alive --> requêtes par seconde quand les clients gardaient leurs connexions,
et <!-- abaques: tls-new-connection --> quand chaque requête en ouvrait une nouvelle.

- **Laissez les clients garder leurs connexions.** Les navigateurs le font. Regardez vos scripts et votre répartiteur de charge.
- **Préférez un certificat ECDSA.** Nous avons mesuré avec P-256, en TLS 1.3 et sans reprise de session. Avec un certificat RSA de 2048 bits, la
  gateway a ouvert environ trois fois moins de connexions : comptez trois fois plus de CPU pour les nouvelles connexions.
- **Un échange de clés post-quantique coûte un peu plus.** Avec X25519MLKEM768 au lieu de X25519, la gateway a ouvert 9 % de connexions en
  moins sur un CPU et 13 % sur quatre. Beaucoup de clients récents le demandent.

## Le calcul

1. Le temps de CPU d'une requête est le nombre de CPU du test, divisé par les requêtes par seconde atteintes.
2. Le WAF ajoute son propre temps, pour la part des requêtes qu'il inspecte.
   Quand la gateway fait le HTTPS, le chiffrement et les nouvelles connexions ajoutent le leur.
3. Ce temps, multiplié par les requêtes par seconde en pointe et divisé par la vitesse de vos CPU, donne les CPU occupés.
4. Ils sont répartis entre des gateways qui restent sous l'utilisation maximale, puis celles de secours sont ajoutées.
5. La mémoire est le double du plus haut pic mesuré avec 5 000 connexions et autant de CPU ou moins, arrondi aux 256 Mo supérieurs.
   Avec le WAF, il faut la version 0.6.0 ou une plus récente : le moteur de la 0.5.0 prend beaucoup plus de mémoire.

Pour une gateway de 2 CPU sans mesure propre, nous prenons celle de 4 CPU : chaque CPU y a fait moins de travail, l'estimation reste donc prudente.
Les neuf plugins n'ont été mesurés qu'avec deux workers.

## Les autres composants

| Composant | Ce qui le fait grandir |
| --- | --- |
| Control plane | Les gateways et les changements de configuration. Vos requêtes n'y passent jamais |
| PostgreSQL | Les rapports des gateways, la configuration, les utilisateurs et le journal d'audit. Les gateways ne le lisent jamais |
| Redis ou Valkey, pour les [quotas partagés](operations.md#quotas-partages-entre-gateways) | Les compteurs et les gateways. Elles échangent des totaux en arrière-plan, pas chaque requête |

Le calculateur ne compte que les gateways. Nous n'avons pas mesuré ce qu'il faut à Redis ou Valkey.

### Combien de gateways pour un control plane

Un seul control plane a servi **9 000 gateways simulées** dans notre test, sans erreur. C'est un ordre de grandeur, pas une garantie : nous
n'avons pas cherché la limite. Les services sont ceux qui sont actifs sur chaque gateway.

| Gateways | Services | CPU control plane | Sa mémoire | CPU PostgreSQL |
| --- | --- | --- | --- | --- |
| 1 000 | 20 | 0,12 | 0,2 Go | 0,17 |
| 5 000 | 20 | 0,40 | 0,8 Go | 0,55 |
| 9 000 | 20 | 0,63 | 1,5 à 1,9 Go | 0,91 |
| 1 000 | 500 | 0,38 | 0,8 Go | 0,94 |

- **Le portail ralentit en premier.** Ce que lit la carte de l'infrastructure a pris 1,1 seconde avec 9 000 gateways, et 3,4 secondes avec
  1 000 gateways de 500 services actifs.
- **PostgreSQL travaille plus que le control plane**, car il enregistre chaque rapport. Un [`SOAIG_REPORT_PERIOD`](settings.md) plus long le
  ménage.

Mesuré le 30 décembre 2026, sur le code qui prépare la version 0.12.0, avec un rapport toutes les 5 secondes. Le control plane, PostgreSQL et
les gateways simulées partageaient une machine virtuelle de 4 CPU, et la configuration était minuscule. Chaque ligne est un seul test de
12 secondes. Nous n'avons essayé ni un vrai réseau, ni une grosse configuration, ni un redémarrage du control plane sous cette charge.

## Ce qu'il ne sait pas

- **Les gros corps et les API lentes.** Notre API de test envoie aussitôt une réponse minuscule. La taille des réponses ne donne que le
  réseau nécessaire : elle ne change pas le nombre de CPU.
- **Les connexions qui restent ouvertes**, comme WebSocket ou les réponses d'un LLM. Surveillez la mémoire et les connexions.
- **Le WAF sur les petits corps JSON depuis la 0.6.0.** Le chiffre pour un objet JSON vient de cette version. Celui pour dix objets a été
  mesuré sur la [0.10.0](performance.md#la-version-0100-face-a-la-090).
- **Les autres plugins**, y compris ceux de l'IA. `jwt`, `pricing`, `geoip` et `data-mapper` sont mesurés plus bas, mais pas dans le calcul : le
  coût de `data-mapper` dépend de vos filtres. Le test à neuf plugins ne cherchait pas la limite de la gateway : elle peut faire mieux.
- **Le WAF face aux attaques et aux gros corps.** Son coût dépend du nombre de valeurs à inspecter.

Ensuite, [surveillez la charge des workers](operations.md#surveiller-la-charge) : elle vous dit quand ajouter une gateway.

## Les mesures

Le calculateur les lit dans [un seul fichier](https://github.com/soaig-org/soaig-docs/blob/main/data/abaques.json), que
chaque test de performance complète. Pour chaque cas, le dernier test compte. Le débit vient du [Mac de nos tests](performance.md#conditions).
Les neuf plugins sont `correlation-id`, `prometheus`, `key-auth`, `rate-limiting`, `request-transformer`, `response-transformer`, `http-log`, `fluent-bit` et `opentelemetry`.

### Débit

<!-- abaques: throughput -->

Avec une connexion par requête, le p99 part de l'envoi de la requête. Le client attend aussi la connexion et la poignée de main, qui ne
sont pas dans ce chiffre.

### Mémoire

Mesurée sur une machine virtuelle dans le cloud avec 4 CPU, avec 100 routes et 5 000 connexions : le pic du conteneur pendant 40 secondes à pleine charge.
Des requêtes y ont échoué, car la charge dépassait ce que cette machine peut servir.

<!-- abaques: memory -->
