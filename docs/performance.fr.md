---
title: "Performance de l'API Gateway : débit et latence"
description: "Combien de requêtes Soaig 0.11.0 sert sur un et quatre CPU, avec et sans HTTPS, sa latence, le coût de son WAF, et les commandes pour refaire la mesure."
---

# Performance et stabilité

Sur un CPU, Soaig 0.11.0 sert environ 62 000 requêtes par seconde sans plugin, et 49 000 avec un quota et une clé d'API. Les
conditions et les limites de ce test sont plus bas : lisez-les avec les chiffres.
Le [WAF](#limpact-du-waf) a sa propre partie.

Cette page donne la dernière version mesurée. Quand un chiffre vient d'une version plus ancienne, le texte dit laquelle. Ce que chaque version
a changé est dans le [journal des versions](changelog.md).

Le calculateur de la page [Dimensionner votre infrastructure](sizing.md) traduit ces chiffres en gateways, en CPU et en mémoire pour votre trafic.

## Débit et latence

<!-- diagram: performance -->

| Cas | 1 CPU, req/s | 1 CPU, p99 | 4 CPU, req/s | 4 CPU, p99 |
| --- | --- | --- | --- | --- |
| Réponse minuscule, en HTTP | 62 565 | 1,5 ms | 136 510 | 2,7 ms |
| Journal d'accès actif | 53 949 | 1,7 ms | 119 390 | 3,3 ms |
| Quota | 52 902 | 1,7 ms | 124 763 | 3,5 ms |
| Quota et clé d'API | 49 483 | 1,8 ms | 119 521 | 3,4 ms |
| `jwt`, toujours le même jeton | 42 633 | 2,1 ms | 112 091 | 3,5 ms |
| `pricing` avec un budget | 55 075 | 1,7 ms | 127 166 | 3,4 ms |
| `waf`, `GET` | 13 340 | 6,8 ms | 49 625 | 12 ms |
| `waf`, `POST` de 10 objets | 3 287 | 25 ms | 11 985 | 24 ms |
| Réponses de 64 Ko | 30 478 | 3,0 ms | 83 670 | 4,2 ms |
| Réponses de 1 Mo | 2 289 | 41 ms | 10 841 | 89 ms |

Médiane de 3 tours de 10 secondes, 5 pour le WAF, le 29 décembre 2026. Aucune erreur. Sur un CPU, un même cas peut varier de près de 10 % d'un
tour à l'autre : les petits écarts ne veulent rien dire.

Face à la 0.10.0, dans les mêmes tours, une seule perte est nette : le HTTPS sert 3,6 % de requêtes en moins sur un CPU quand chaque requête
ouvre une nouvelle connexion.

## Avec HTTPS

100 routes sans plugin. Le chiffrement coûte peu. Ouvrir une connexion coûte cher. Le TLS mutuel vérifie en plus le
[certificat du client](operations.md#tls-mutuel-mtls). En requêtes par seconde :

| Connexions | CPU | HTTPS | HTTPS, p99 | TLS mutuel | TLS mutuel, p99 |
| --- | --- | --- | --- | --- | --- |
| Gardées | 1 | 58 735 | 1,6 ms | 57 202 (-3 %) | 1,7 ms |
| Gardées | 4 | 126 481 | 3,5 ms | 125 029 (-1 %) | 2,9 ms |
| Une nouvelle pour chaque requête | 1 | 5 135 | 13 ms | 3 288 (-36 %) | 19 ms |
| Une nouvelle pour chaque requête | 4 | 17 172 | 29 ms | 11 594 (-32 %) | 40 ms |

- **Sur des connexions qui restent ouvertes**, HTTPS prend environ 8 % du débit de HTTP.
- **Avec une nouvelle connexion par requête**, la gateway sert 7 à 11 fois moins de requêtes. Laissez vos clients garder leurs connexions.
- **Le TLS mutuel** est vérifié à l'ouverture de la connexion. Il coûte peu aux clients qui gardent leurs connexions, et environ un tiers du
  débit aux autres.
- Le p99 part de l'envoi de la requête. Sur une nouvelle connexion, le client attend aussi la négociation, qui n'est pas dans ce chiffre.

Médiane de 5 tours de 10 secondes, avec des certificats ECDSA P-256, signés directement par l'autorité. Aucune erreur. Une chaîne plus longue ou
des clés RSA coûtent plus cher : sur la 0.4.0, la gateway ouvrait environ trois fois moins de connexions avec un certificat RSA de 2048 bits.

## Conditions et limites

### Conditions

| Élément | Valeur |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro à 15 cœurs, 24 Go de mémoire, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, machine virtuelle avec 15 CPU et 8,3 Go, Linux arm64 |
| Gateway | Soaig 0.11.0, construite sur le Mac depuis son code source, pour arm64 |
| Un CPU | Un CPU et un worker pour la gateway, deux CPU pour l'API de test, six pour le générateur de charge, 64 connexions |
| Quatre CPU | Quatre CPU et quatre workers pour la gateway, quatre CPU pour l'API de test, sept pour le générateur de charge, 256 connexions |
| Charge | wrk 4.1.0, une centaine de routes, requêtes `GET` avec une minuscule réponse JSON, sauf quand le cas dit autre chose |
| Réglages de Soaig | Fichier déclaratif, journaux d'accès coupés sauf sur leur ligne, quota compté sur le nœud |

### Ce que ces chiffres ne disent pas

- **Ne prenez pas ces chiffres pour ceux de votre serveur.** Docker tourne dans une machine virtuelle sur ce Mac, et le générateur de
  charge partage l'ordinateur avec la gateway.
- Les réponses sont minuscules et immédiates. Vos API sont plus lentes, et ce sont elles qui limiteront le plus souvent.
- HTTP/2, les API lentes, amd64, les tests longs, gRPC, le TLS mutuel vers un service et les plugins LLM et MCP ne sont pas mesurés.
- Nous avons écrit Soaig et ce banc de mesure. Lancez-le vous-même, et
  [dites-nous](https://github.com/soaig-org/soaig-core/issues) ce que vous trouvez.

### Refaire la mesure

Docker suffit. Les [scripts](https://github.com/soaig-org/soaig-bench) écrivent la configuration et
nomment la version de Soaig qu'ils mesurent. Ils couvrent les cas principaux de cette page, pas tous.
`run.sh` mesure aussi une autre gateway, comme référence. Avec les CPU de notre test, sur une machine qui en a 9 :

```bash
git clone https://github.com/soaig-org/soaig-bench
cd soaig-bench
export UPSTREAM_CPUS=1,2 LOAD_CPUS=3-8
./run.sh 10 3
./tls.sh 10 3
```

Pour quatre CPU, sur une machine qui en a 15 :

```bash
export GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256
./run.sh 10 3
./tls.sh 10 3
```

## L'impact du WAF

Le [WAF](plugins/security.md#waf) lit chaque requête avec des centaines de règles, ce qui prend du temps de calcul. C'est le plugin le plus
coûteux que nous avons mesuré : voici la même gateway sans lui, puis avec lui.

<!-- diagram: performance-waf -->

### À pleine charge

Avec 64 connexions, c'est le processeur de la gateway qui limite. Sur un CPU, avec la 0.6.0, la dernière version mesurée avec et sans lui :

| Requête | Sans, req/s | Avec, req/s | Divisé par | Sans, p99 | Avec, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 64 580 | 13 669 | 4,7 | 1,46 ms | 6,7 ms |
| `POST`, 1 objet | 63 816 | 9 153 | 7,0 | 1,52 ms | 10 ms |
| `POST`, 10 objets | 57 541 | 3 291 | 17,5 | 1,66 ms | 25 ms |

### À faible charge

Avec une requête à la fois, sur un CPU, voici ce que le WAF ajoute à chaque requête. Le p99 du dessus est surtout le temps où les
requêtes attendent un processeur occupé :

| Requête | Sans, médiane | Avec, médiane | Sans, p99 | Avec, p99 |
| --- | --- | --- | --- | --- |
| `GET` | 0,08 ms | 0,13 ms | 0,10 ms | 0,19 ms |
| `POST`, 1 objet | 0,07 ms | 0,17 ms | 0,11 ms | 0,25 ms |
| `POST`, 10 objets | 0,07 ms | 0,37 ms | 0,11 ms | 0,52 ms |

### Ce qu'il faut en faire

- Ce qui compte est le nombre de valeurs à inspecter : un long corps JSON coûte plus qu'un court.
- Activez-le sur les routes qui en ont besoin. Une route sans le plugin ne passe pas par le moteur.
- Donnez plus de CPU à la gateway.

Le moteur est en Rust depuis la 0.5.0. Sur un CPU avec 64 connexions, il a servi 4 à 11 fois plus de requêtes que celui de la 0.4.0, sur la
même machine à quelques heures d'écart.

Médiane de 3 tours de 10 secondes, le 24 décembre 2026, sur la même machine que plus haut, avec le plugin en mode
`block` et ses autres réglages par défaut. Aucune requête n'a échoué. La pleine charge est mesurée sur une gateway construite juste avant la
0.6.0, et la faible charge avec la 0.5.0 : à une connexion, les deux prennent le même temps. Les attaques et les gros corps ne sont pas mesurés.

Pour refaire la mesure, avec quatre CPU à la dernière ligne. Ce script donne un fil au générateur de charge, contre deux dans nos tests à pleine
charge. Vos résultats seront donc différents :

```bash
git clone https://github.com/soaig-org/soaig-bench
cd soaig-bench
UPSTREAM_CPUS=1,2 LOAD_CPUS=3,4 ./waf.sh 10 3
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 WORKERS=4 ./waf.sh 10 3
```

## Le coût de trois autres plugins

Chacun dans la dernière version où il a été mesuré avec et sans, en tours de 10 secondes sur la même machine :

- **[`pricing`](plugins/traffic.md#cost-budget)** avec un budget prend 12 % du débit avec un CPU et 7 % avec quatre, avec la 0.11.0. Avec la
  0.7.0, un budget qui refuse des appels prenait 5 à 6 % de plus que le plugin sans budget. L'échange avec le control plane n'est pas mesuré.
- **[`geoip`](plugins/security.md#geoip)** prend environ 12 % du débit avec un CPU, avec la 0.11.0, quand il refuse un pays et ajoute
  celui du client dans un en-tête.
- **[`data-mapper`](plugins/transformation.md#data-mapper)** dépend du filtre et de la taille du document. Ici, avec la 0.5.0, un filtre réécrit
  chaque objet de la requête, et un autre la réponse, sur un CPU :

| Requête | Sans, req/s | Avec, req/s | Divisé par | Sans, p99 | Avec, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET`, réponse transformée | 69 739 | 20 496 | 3,4 | 1,3 ms | 5,3 ms |
| `POST`, 1 objet | 68 030 | 15 466 | 4,4 | 1,4 ms | 6,2 ms |
| `POST`, 10 objets | 64 094 | 9 271 | 6,9 | 1,4 ms | 9,2 ms |

## Endurance

Avec la 0.11.0, neuf plugins, des quotas partagés dans Valkey et une nouvelle configuration toutes les 3 secondes environ, Soaig
a servi 20 millions de requêtes en 10 minutes, sans erreur.

| Mesure | Résultat |
| --- | --- |
| Débit, 2 workers | 33 256 requêtes par seconde |
| Latence | 0,9 ms en médiane, 3,1 ms au p99 |
| Changements de configuration | 189 |
| Mémoire privée des workers | 65 Mo en début de test, 67 Mo à la fin |

La mémoire est restée stable. Dix minutes, c'est trop court pour exclure une fuite lente. Des tests plus longs suivront.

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

- Un changement qui coûte plus de 5 % de débit ou de latence p99 n'est pas fusionné.

## Ce qui le permet

Le control plane prépare à l'avance tout ce qui peut l'être. Sur le chemin d'une requête, la gateway ne
fait que lire des tables en mémoire. Les quotas sont comptés localement et synchronisés en arrière-plan,
et les journaux partent par lots après la réponse.
