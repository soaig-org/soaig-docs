---
title: "Performance : Soaig comparé à Kong"
description: "Soaig 0.2.0 et Kong 3.9 sur la même machine : débit, latence, conditions, limites et commandes pour refaire la mesure."
---

# Performance et stabilité

Sur la même machine, avec la même configuration, Soaig 0.2.0 sert plus de requêtes que Kong 3.9 dans les
quatre scénarios mesurés. Les conditions et les limites de ce test sont plus bas : lisez-les avec les chiffres.

## Comparé à Kong

<!-- diagram: performance -->

| Scénario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 75 906 | 56 196 | 135 % | 2,3 ms | 2,8 ms |
| 100 routes | 74 802 | 56 377 | 133 % | 1,2 ms | 2,5 ms |
| 100 routes, quota | 65 958 | 21 361 | 309 % | 1,5 ms | 11,2 ms |
| 100 routes, quota, clé d'API | 61 703 | 18 261 | 338 % | 1,5 ms | 12,8 ms |

Médiane de 3 tours de 20 secondes, le 22 décembre 2026. Aucune erreur d'un côté comme de l'autre.
Entre le tour le plus lent et le plus rapide, Soaig a varié de 2 à 6 % et Kong de 2 à 25 % : les petits écarts ne
veulent rien dire.

### Sur quatre CPU

Le même test, avec 4 workers et 256 connexions, en 3 tours de 15 secondes :

| Scénario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 152 520 | 121 356 | 126 % | 2,7 ms | 3,7 ms |
| 100 routes | 150 273 | 118 231 | 127 % | 2,4 ms | 4,0 ms |
| 100 routes, quota | 137 525 | 61 385 | 224 % | 2,7 ms | 14,0 ms |
| 100 routes, quota, clé d'API | 132 157 | 55 303 | 239 % | 2,9 ms | 15,0 ms |

!!! warning "251 erreurs que nous n'expliquons pas"
    Un tour de Soaig, avec quota, a compté 251 erreurs sur environ 2,06 millions de requêtes (0,012 %). Le banc de mesure
    n'a pas gardé leur nature : nous n'en connaissons donc pas la cause. Le même scénario, relancé 14 fois, n'a donné aucune
    erreur sur environ 33 millions de requêtes. Kong n'a eu aucune erreur.

### Conditions

| Élément | Valeur |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro à 15 cœurs, 24 Go de mémoire, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, machine virtuelle avec 15 CPU et 8,3 Go, Linux arm64 |
| Gateways | Soaig 0.2.0 et Kong 3.9.5, depuis leurs images sur Docker Hub, l'une après l'autre |
| Un CPU | Un CPU et un worker pour la gateway, un CPU pour l'API de test, deux pour le générateur de charge, 64 connexions |
| Quatre CPU | Quatre CPU et quatre workers pour la gateway, quatre CPU pour l'API de test, sept pour le générateur de charge, 256 connexions |
| Charge | wrk 4.1.0, requêtes `GET` en HTTP avec une minuscule réponse JSON |
| Réglages de Soaig | Fichier déclaratif, journaux d'accès coupés, quota compté sur le nœud |
| Réglages de Kong | Fichier déclaratif, journaux d'accès coupés, `policy: local` pour le quota, le reste par défaut |

Entre les étapes du test, le processeur du Mac était inactif à environ 93 %.

### Ce que ces chiffres ne disent pas

- **Lisez le ratio, pas le débit.** Docker tourne dans une machine virtuelle sur ce Mac, et le générateur de
  charge partage l'ordinateur avec les gateways. Un serveur donnera d'autres chiffres.
- **L'écart avec quota ne concerne qu'un plugin de Kong, dans un seul mode.** Il ne dit pas que Soaig est trois fois plus
  rapide en général : sans plugin, l'écart est d'environ un tiers sur un CPU, et d'un quart sur quatre.
- Kong n'a pas été optimisé. Un expert peut en tirer davantage.
- HTTPS, les gros corps, les API lentes, amd64 et les tests longs ne sont pas mesurés.
- Nous avons écrit Soaig et ce banc de mesure. Lancez-le vous-même, et
  [dites-nous](https://github.com/soaig-org/soaig-core/issues) si un réglage désavantage Kong.

### Refaire la mesure

Docker suffit. Les [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) écrivent la configuration
des deux gateways :

```bash
git clone --branch v0.2.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.2.0 bench/run.sh 20 3
```

Pour quatre CPU, sur une machine qui en a 15 :

```bash
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256 \
  SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.2.0 bench/run.sh 15 3
```

## Endurance

Avec neuf plugins, des quotas partagés dans Valkey et une nouvelle configuration toutes les 3 secondes environ, Soaig
a servi 18 millions de requêtes en 10 minutes, sans erreur.

| Mesure | Résultat |
| --- | --- |
| Débit, 2 workers | 30 361 requêtes par seconde |
| Latence | 1,0 ms en médiane, 6,4 ms au p99 |
| Changements de configuration | 189 |
| Mémoire des workers | 163 Mo en début de test, 166 Mo à la fin |

- À cette charge, `http-log` et `fluent-bit` n'ont pas pu tout envoyer : des entrées de journal ont été perdues. Les
  requêtes n'ont pas été touchées.
- Ces chiffres ne se comparent pas à ceux de la 0.1.0 : le test inclut maintenant `fluent-bit`.
- Dix minutes, c'est trop court pour exclure une fuite lente. Des tests plus longs suivront.

## Objectifs de stabilité

Ces tests sont l'objectif de la v1.0. Aujourd'hui, un test d'endurance d'une heure est programmé chaque nuit.

| Test | Ce qu'on fait | Ce qu'on attend |
| --- | --- | --- |
| Endurance | Charge constante pendant 24 heures, plugins essentiels actifs | Mémoire et latence stables, aucun 5xx dû à la gateway |
| Configuration sous charge | Une nouvelle configuration toutes les 5 secondes pendant une heure | Aucune requête perdue |
| Surcharge | Jusqu'à 150 % de la capacité, puis retour à la normale | Pas de crash, des refus propres, une latence normale en moins d'une minute |
| Connexions longues | 10 000 flux tenus pendant une heure | Aucun flux coupé par un changement de configuration |
| Pannes | Perte du control plane, de Redis, d'une API, d'un worker | Le trafic continue |
| Montée de version | D'une version à la suivante, nœud par nœud | Aucune erreur vue par les clients |

## Objectifs de performance

- Au moins 90 % du débit de Kong dès la v0.1, sur les mêmes scénarios et la même machine.
- Un changement qui coûte plus de 5 % de débit ou de latence p99 n'est pas fusionné.

## Ce qui le permet

Le control plane prépare à l'avance tout ce qui peut l'être. Sur le chemin d'une requête, la gateway ne
fait que lire des tables en mémoire. Les quotas sont comptés localement et synchronisés en arrière-plan,
et les journaux partent par lots après la réponse.
