---
title: "Performance : Soaig comparé à Kong"
description: "Soaig 0.3.0 et Kong 3.9 sur la même machine : débit, latence, conditions, limites et commandes pour refaire la mesure."
---

# Performance et stabilité

Sur la même machine, avec la même configuration, Soaig 0.3.0 sert plus de requêtes que Kong 3.9 dans les
quatre scénarios mesurés. Les conditions et les limites de ce test sont plus bas : lisez-les avec les chiffres.

## Comparé à Kong

<!-- diagram: performance -->

| Scénario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 76 515 | 58 094 | 132 % | 1,2 ms | 2,5 ms |
| 100 routes | 74 663 | 57 039 | 131 % | 1,3 ms | 2,5 ms |
| 100 routes, quota | 66 484 | 20 317 | 327 % | 1,4 ms | 10,4 ms |
| 100 routes, quota, clé d'API | 60 204 | 18 816 | 320 % | 1,6 ms | 12,5 ms |

Médiane de 3 tours de 20 secondes, dans la nuit du 22 au 23 décembre 2026. Aucune erreur d'un côté comme de l'autre.
Entre le tour le plus lent et le plus rapide, Soaig a varié de 2 à 7 % et Kong de 2 à 16 % : les petits écarts ne
veulent rien dire.

### Sur quatre CPU

Le même test, avec 4 workers et 256 connexions, en 3 tours de 15 secondes :

| Scénario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 149 689 | 119 306 | 125 % | 2,5 ms | 3,8 ms |
| 100 routes | 145 368 | 117 465 | 124 % | 2,5 ms | 3,9 ms |
| 100 routes, quota | 134 220 | 59 625 | 225 % | 2,9 ms | 14,7 ms |
| 100 routes, quota, clé d'API | 128 849 | 54 094 | 238 % | 3,0 ms | 16,0 ms |

!!! note "250 délais dépassés dans un tour"
    Le troisième tour de Soaig avec quota et clé d'API a compté 250 délais dépassés sur 1,92 million de requêtes (0,013 %). Un
    délai dépassé veut dire plus de 2 secondes, mais la réponse la plus lente de ce tour a pris 6,1 ms, et la gateway n'a
    noté aucune erreur. Nous pensons que le générateur de charge s'est trompé : quand l'horloge de la machine recule, il compte
    des délais dépassés qui n'ont pas eu lieu. Nous l'avons reproduit sans gateway, mais nous n'avons pas vu l'horloge bouger
    pendant ce tour : c'est très probable, pas prouvé. Les 251 erreurs publiées pour la 0.2.0 ont la même allure. Kong n'a eu
    aucune erreur.

### Comparé à Soaig 0.2.0

Soaig 0.3.0 est un peu plus lent que la 0.2.0, sur un CPU :

| Scénario | 0.2.0, req/s | 0.3.0, req/s | Écart |
| --- | --- | --- | --- |
| 1 route | 77 787 | 72 412 | -7 % |
| 100 routes | 76 344 | 73 564 | -4 % |
| 100 routes, quota | 67 038 | 65 094 | -3 % |
| 100 routes, quota, clé d'API | 61 292 | 60 621 | -1 % |

L'écart est proche de la variation d'un tour à l'autre. Mais la 0.2.0 reste devant quand elle passe en premier : de 2 % avec
1 route et de 5 % avec 100 routes, les deux scénarios que nous avons refaits. Nous n'en avons pas mesuré la cause.

### Conditions

| Élément | Valeur |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro à 15 cœurs, 24 Go de mémoire, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, machine virtuelle avec 15 CPU et 8,3 Go, Linux arm64 |
| Gateways | Soaig 0.3.0 et Kong 3.9.5, depuis leurs images sur Docker Hub, l'une après l'autre |
| Un CPU | Un CPU et un worker pour la gateway, un CPU pour l'API de test, deux pour le générateur de charge, 64 connexions |
| Quatre CPU | Quatre CPU et quatre workers pour la gateway, quatre CPU pour l'API de test, sept pour le générateur de charge, 256 connexions |
| Charge | wrk 4.1.0, requêtes `GET` en HTTP avec une minuscule réponse JSON |
| Réglages de Soaig | Fichier déclaratif, journaux d'accès coupés, quota compté sur le nœud |
| Réglages de Kong | Fichier déclaratif, journaux d'accès coupés, `policy: local` pour le quota, le reste par défaut |

Entre les étapes du test, le processeur du Mac était inactif de 81 à 99 %.

### Ce que ces chiffres ne disent pas

- **Lisez le ratio, pas le débit.** Docker tourne dans une machine virtuelle sur ce Mac, et le générateur de
  charge partage l'ordinateur avec les gateways. Un serveur donnera d'autres chiffres.
- **L'écart avec quota ne concerne qu'un plugin de Kong, dans un seul mode.** Il ne dit pas que Soaig est trois fois plus
  rapide en général : sans plugin, l'écart est d'environ un tiers sur un CPU, et d'un quart sur quatre.
- Kong n'a pas été optimisé. Un expert peut en tirer davantage.
- HTTPS, les gros corps, les API lentes, amd64, les tests longs et les plugins LLM et MCP ne sont pas mesurés.
- Nous avons écrit Soaig et ce banc de mesure. Lancez-le vous-même, et
  [dites-nous](https://github.com/soaig-org/soaig-core/issues) si un réglage désavantage Kong.

### Refaire la mesure

Docker suffit. Les [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) écrivent la configuration
des deux gateways :

```bash
git clone --branch v0.3.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.3.0 bench/run.sh 20 3
```

Pour quatre CPU, sur une machine qui en a 15 :

```bash
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256 \
  SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.3.0 bench/run.sh 15 3
```

## Le plugin waf

Le [WAF](plugins.md#waf) lit chaque requête avec des centaines de règles, ce qui prend du temps de calcul. Sur un CPU, avec une
requête à la fois :

| Requête | Sans WAF, médiane | Avec WAF, médiane | Ajouté |
| --- | --- | --- | --- |
| `GET`, deux paramètres | 0,07 ms | 0,34 ms | 0,3 ms |
| `POST`, 1 objet JSON, 95 octets | 0,07 ms | 0,64 ms | 0,6 ms |
| `POST`, 10 objets JSON, 942 octets | 0,07 ms | 3,43 ms | 3,4 ms |

Ce qui compte est le nombre de valeurs à inspecter. Avec 64 connexions, c'est le processeur de la gateway qui
limite. En requêtes par seconde :

| Requête | 1 CPU, sans | 1 CPU, avec | 4 CPU, sans | 4 CPU, avec |
| --- | --- | --- | --- | --- |
| `GET`, deux paramètres | 70 724 | 3 098 | 247 995 | 10 479 |
| `POST`, 1 objet JSON, 95 octets | 69 310 | 1 408 | 247 691 | 4 653 |
| `POST`, 10 objets JSON, 942 octets | 65 964 | 246 | 241 015 | 950 |

Activez-le donc sur les routes qui en ont besoin, et donnez plus de CPU à la gateway. Une route sans le plugin ne passe pas par le
moteur.

Médiane de 3 tours de 15 secondes, dans la nuit du 22 au 23 décembre 2026, sur la même machine que plus haut, avec le plugin en mode
`block` et ses autres réglages par défaut. La gateway a été construite depuis le
[commit 897628a](https://github.com/soaig-org/soaig-core/commit/897628ae2ef2165ca9b00d49f15d3c95d0e05d9c), avant la sortie de la
0.4.0. Quatre CPU veut dire quatre workers. Une requête a échoué, sans le plugin, dans un des 72 tours : nous ne savons pas pourquoi,
et cela ne s'est pas reproduit quand nous avons relancé ce cas. Les attaques et les gros corps ne sont pas mesurés.

Pour refaire la mesure, dans une copie de soaig-core à ce commit :

```bash
docker build -f docker/gateway.Dockerfile -t soaig-gateway .
docker build -f docker/bench.Dockerfile -t soaig-bench .
bench/waf.sh 15 3
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-5 LOAD_CPUS=6-7 WORKERS=4 bench/waf.sh 15 3
```

## Endurance

Avec neuf plugins, des quotas partagés dans Valkey et une nouvelle configuration toutes les 3 secondes environ, Soaig
a servi 18 millions de requêtes en 10 minutes, sans erreur.

| Mesure | Résultat |
| --- | --- |
| Débit, 2 workers | 30 807 requêtes par seconde |
| Latence | 1,0 ms en médiane, 6,0 ms au p99 |
| Changements de configuration | 189 |
| Mémoire des workers | 184 Mo en début de test, 192 Mo à la fin |

- À cette charge, `http-log` et `fluent-bit` n'ont pas pu tout envoyer : des entrées de journal ont été perdues. Les
  requêtes n'ont pas été touchées.
- Avec le même test, la 0.2.0 servait autant de requêtes, avec environ 25 Mo de mémoire en moins.
- La mémoire a surtout augmenté dans les 100 premières secondes. Dix minutes, c'est trop court pour exclure une fuite lente. Des tests plus longs suivront.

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
