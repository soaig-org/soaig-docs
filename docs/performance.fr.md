---
title: "Performance : Soaig comparé à Kong"
description: "Soaig 0.1.0 et Kong 3.9 sur la même machine : débit, latence, conditions, limites et commandes pour refaire la mesure."
---

# Performance et stabilité

Sur la même machine, avec la même configuration, Soaig 0.1.0 sert plus de requêtes que Kong 3.9 dans les
quatre scénarios mesurés. Les conditions et les limites de ce test sont plus bas : lisez-les avec les chiffres.

## Comparé à Kong

<!-- diagram: performance -->

| Scénario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 70 377 | 52 335 | 134 % | 2,0 ms | 2,9 ms |
| 100 routes | 74 005 | 53 878 | 137 % | 1,7 ms | 2,9 ms |
| 100 routes, quota | 69 864 | 19 787 | 353 % | 1,6 ms | 11,9 ms |
| 100 routes, quota, clé d'API | 61 773 | 17 700 | 349 % | 1,8 ms | 13,2 ms |

Médiane de 3 tours de 15 secondes, le 22 décembre 2026. Aucune erreur d'un côté comme de l'autre.
Entre le tour le plus lent et le plus rapide, Soaig a varié de 4 à 8 % et Kong de 9 à 28 % : les petits écarts ne
veulent rien dire.

### Conditions

| Élément | Valeur |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro à 15 cœurs, 24 Go de mémoire, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, machine virtuelle avec 15 CPU et 8,3 Go, Linux arm64 |
| Gateways | Soaig 0.1.0 et Kong 3.9.5, depuis leurs images sur Docker Hub, l'une après l'autre |
| CPU | Un CPU et un worker pour la gateway, un CPU pour l'API de test, deux pour le générateur de charge |
| Charge | wrk 4.1.0, 64 connexions, requêtes `GET` en HTTP avec une minuscule réponse JSON |
| Réglages de Soaig | Fichier déclaratif, journaux d'accès coupés, quota compté sur le nœud |
| Réglages de Kong | Fichier déclaratif, journaux d'accès coupés, `policy: local` pour le quota, le reste par défaut |

La gateway utilisait environ 98 % de son CPU, alors que l'API de test et le générateur de charge gardaient de la
marge : c'est elle qui limitait le débit. Les autres programmes du Mac étaient ouverts, mais n'ont pas été mesurés.

### Ce que ces chiffres ne disent pas

- **Lisez le ratio, pas le débit.** Docker tourne dans une machine virtuelle sur ce Mac, et le générateur de
  charge partage l'ordinateur avec les gateways. Un serveur donnera d'autres chiffres.
- **L'écart avec quota ne concerne qu'un plugin de Kong, dans un seul mode.** Il ne dit pas que Soaig est trois fois plus
  rapide en général : sans plugin, l'écart est d'environ un tiers.
- Kong n'a pas été optimisé. Un expert peut en tirer davantage.
- HTTPS, les gros corps, les API lentes, amd64 et les tests longs ne sont pas mesurés.
- Nous avons écrit Soaig et ce banc de mesure. Lancez-le vous-même, et
  [dites-nous](https://github.com/soaig-org/soaig-core/issues) si un réglage désavantage Kong.

### Refaire la mesure

Docker suffit. Les [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) écrivent la configuration
des deux gateways :

```bash
git clone --branch v0.1.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.1.0 bench/run.sh 15 3
```

## Endurance

Avec huit plugins, des quotas partagés dans Valkey et une nouvelle configuration toutes les 3 secondes environ, Soaig
a servi 5,3 millions de requêtes en 2 minutes, sans erreur.

| Mesure | Résultat |
| --- | --- |
| Débit, 2 workers | 44 233 requêtes par seconde |
| Latence | 0,6 ms en médiane, 4,3 ms au p99 |
| Changements de configuration | 37 |
| Mémoire des workers | 107 Mo au début, 110 Mo à la fin |

Deux minutes, c'est trop court pour exclure une fuite lente. Des tests plus longs suivront.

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
