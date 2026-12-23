---
title: "Performance : Soaig comparé à Kong"
description: "Soaig 0.4.0 et Kong 3.9 sur la même machine : débit, latence, conditions, limites et commandes pour refaire la mesure."
---

# Performance et stabilité

Sur la même machine, avec la même configuration, Soaig 0.4.0 sert plus de requêtes que Kong 3.9 dans les
quatre scénarios mesurés. Les conditions et les limites de ce test sont plus bas : lisez-les avec les chiffres.
Le WAF a un coût élevé, [mesuré à part](#limpact-du-waf).

## Comparé à Kong

<!-- diagram: performance -->

| Scénario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 72 894 | 58 398 | 125 % | 1,3 ms | 2,4 ms |
| 100 routes | 71 415 | 57 219 | 125 % | 1,3 ms | 2,4 ms |
| 100 routes, quota | 64 392 | 20 374 | 316 % | 1,5 ms | 11,1 ms |
| 100 routes, quota, clé d'API | 57 957 | 17 958 | 323 % | 1,7 ms | 12,6 ms |

Médiane de 3 tours de 20 secondes, le 23 décembre 2026. Aucune erreur d'un côté comme de l'autre. Entre le tour le plus lent et
le plus rapide, Soaig a varié de 4 à 6 % et Kong de 2 à 21 % : les petits écarts ne veulent rien dire.

### Sur quatre CPU

Le même test, avec 4 workers et 256 connexions, en 3 tours de 15 secondes :

| Scénario | Soaig, req/s | Kong, req/s | Ratio | Soaig, p99 | Kong, p99 |
| --- | --- | --- | --- | --- | --- |
| 1 route | 147 261 | 120 384 | 122 % | 2,5 ms | 3,7 ms |
| 100 routes | 143 620 | 116 736 | 123 % | 2,5 ms | 4,0 ms |
| 100 routes, quota | 131 815 | 63 887 | 206 % | 2,7 ms | 12,2 ms |
| 100 routes, quota, clé d'API | 126 080 | 56 062 | 225 % | 3,0 ms | 15,4 ms |

Aucune erreur d'un côté comme de l'autre, ici aussi.

### Comparé à Soaig 0.3.0

Sur un CPU, en 4 tours de 20 secondes, chaque version passant en premier à son tour :

| Scénario | 0.3.0, req/s | 0.4.0, req/s | Écart |
| --- | --- | --- | --- |
| 1 route | 73 547 | 73 952 | +1 % |
| 100 routes | 72 961 | 73 378 | +1 % |
| 100 routes, quota | 65 380 | 63 593 | -3 % |
| 100 routes, quota, clé d'API | 58 974 | 57 927 | -2 % |

Ces écarts restent dans la variation d'un tour à l'autre : le test ne montre pas de différence entre les deux. La
[charge de chaque worker](operations.md#surveiller-la-charge), que la 0.4.0 mesure en permanence, n'a pas de coût visible.

Avec le même test, la 0.3.0 était de 1 à 7 % plus lente que la 0.2.0. Nous n'en avons pas mesuré la cause.

### Conditions

| Élément | Valeur |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro à 15 cœurs, 24 Go de mémoire, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, machine virtuelle avec 15 CPU et 8,3 Go, Linux arm64 |
| Gateways | Soaig 0.4.0 et Kong 3.9.5, depuis leurs images sur Docker Hub, l'une après l'autre |
| Un CPU | Un CPU et un worker pour la gateway, un CPU pour l'API de test, deux pour le générateur de charge, 64 connexions |
| Quatre CPU | Quatre CPU et quatre workers pour la gateway, quatre CPU pour l'API de test, sept pour le générateur de charge, 256 connexions |
| Charge | wrk 4.1.0, requêtes `GET` en HTTP avec une minuscule réponse JSON |
| Réglages de Soaig | Fichier déclaratif, journaux d'accès coupés, quota compté sur le nœud |
| Réglages de Kong | Fichier déclaratif, journaux d'accès coupés, `policy: local` pour le quota, le reste par défaut |

Entre les étapes du test, le processeur du Mac était inactif à 95 % ou plus.

### Ce que ces chiffres ne disent pas

- **Lisez le ratio, pas le débit.** Docker tourne dans une machine virtuelle sur ce Mac, et le générateur de
  charge partage l'ordinateur avec les gateways. Un serveur donnera d'autres chiffres.
- **L'écart avec quota ne concerne qu'un plugin de Kong, dans un seul mode.** Il ne dit pas que Soaig est trois fois plus
  rapide en général : sans plugin, l'écart est d'environ un quart.
- Kong n'a pas été optimisé. Un expert peut en tirer davantage.
- HTTPS, les gros corps, les API lentes, amd64, les tests longs, gRPC et les plugins LLM et MCP ne sont pas mesurés. Le WAF a
  [son propre test](#limpact-du-waf).
- Nous avons écrit Soaig et ce banc de mesure. Lancez-le vous-même, et
  [dites-nous](https://github.com/soaig-org/soaig-core/issues) si un réglage désavantage Kong.

### Refaire la mesure

Docker suffit. Les [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) écrivent la configuration
des deux gateways :

```bash
git clone --branch v0.4.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.4.0 bench/run.sh 20 3
```

Pour quatre CPU, sur une machine qui en a 15 :

```bash
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256 \
  SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.4.0 bench/run.sh 15 3
```

## L'impact du WAF

Le [WAF](plugins.md#waf) lit chaque requête avec des centaines de règles, ce qui prend du temps de calcul. C'est le plugin le plus
coûteux que nous avons mesuré : voici la même gateway sans lui, puis avec lui.

<!-- diagram: performance-waf -->

### Un moteur plus rapide depuis la 0.5.0

La version 0.5.0 remplace le moteur du WAF, Coraza, par un moteur en Rust. Sur un CPU avec 64 connexions, il sert 4 à 11 fois plus
de requêtes :

| Requête | Avant, req/s | Après, req/s | Fois | Avant, p99 | Après, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 3 157 | 12 081 | 3,8 | 56 ms | 11 ms |
| `POST`, 1 objet | 1 399 | 8 310 | 5,9 | 100 ms | 14 ms |
| `POST`, 10 objets | 274 | 3 128 | 11,4 | 316 ms | 46 ms |

Le coût reste élevé : sans le WAF, la même gateway sert environ 68 000 requêtes par seconde. Mesuré le 23 décembre 2026 avec un
prototype du nouveau moteur, sur la machine décrite plus haut.

Les mesures ci-dessous sont celles de la version 0.4.0, avec l'ancien moteur.

### À pleine charge

Avec 64 connexions, c'est le processeur de la gateway qui limite. Sur un CPU :

| Requête | Sans, req/s | Avec, req/s | Divisé par | Sans, p99 | Avec, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 70 724 | 3 098 | 23 | 1,34 ms | 56 ms |
| `POST`, 1 objet | 69 310 | 1 408 | 49 | 1,38 ms | 99 ms |
| `POST`, 10 objets | 65 964 | 246 | 268 | 1,45 ms | 352 ms |

Sur quatre CPU :

| Requête | Sans, req/s | Avec, req/s | Divisé par | Sans, p99 | Avec, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 247 995 | 10 479 | 24 | 0,44 ms | 15 ms |
| `POST`, 1 objet | 247 691 | 4 653 | 53 | 0,44 ms | 24 ms |
| `POST`, 10 objets | 241 015 | 950 | 254 | 0,48 ms | 81 ms |

### À faible charge

Avec une requête à la fois, sur un CPU, voici ce que le WAF ajoute à chaque requête :

| Requête | Sans, médiane | Avec, médiane | Sans, p99 | Avec, p99 |
| --- | --- | --- | --- | --- |
| `GET` | 0,07 ms | 0,34 ms | 0,10 ms | 2,49 ms |
| `POST`, 1 objet | 0,07 ms | 0,64 ms | 0,11 ms | 3,14 ms |
| `POST`, 10 objets | 0,07 ms | 3,43 ms | 0,11 ms | 9,19 ms |

### Ce qu'il faut en faire

- Ce qui compte est le nombre de valeurs à inspecter : un long corps JSON coûte plus qu'un court.
- Activez-le sur les routes qui en ont besoin. Une route sans le plugin ne passe pas par le moteur.
- Donnez plus de CPU à la gateway.

Médiane de 3 tours de 15 secondes, dans la nuit du 22 au 23 décembre 2026, sur la même machine que plus haut, avec le plugin en mode
`block` et ses autres réglages par défaut. La gateway a été construite sur le
Mac, depuis le code de la version 0.4.0. Quatre CPU veut dire quatre workers. Une requête a échoué, sans le plugin, dans un des 72 tours : nous ne savons pas pourquoi,
et cela ne s'est pas reproduit quand nous avons relancé ce cas. Les attaques et les gros corps ne sont pas mesurés.

Pour refaire la mesure :

```bash
git clone --branch v0.4.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/gateway.Dockerfile -t soaig-gateway .
docker build -f docker/bench.Dockerfile -t soaig-bench .
bench/waf.sh 15 3
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-5 LOAD_CPUS=6-7 WORKERS=4 bench/waf.sh 15 3
```

## Endurance

Avec neuf plugins, des quotas partagés dans Valkey et une nouvelle configuration toutes les 3 secondes environ, Soaig
a servi 19 millions de requêtes en 10 minutes, sans erreur. C'est le second passage : le premier a compté 7 délais dépassés,
expliqués plus bas.

| Mesure | Résultat |
| --- | --- |
| Débit, 2 workers | 31 881 requêtes par seconde |
| Latence | 1,0 ms en médiane, 6,2 ms au p99 |
| Changements de configuration | 189 |
| Mémoire des workers | 195 Mo en début de test, 193 Mo à la fin |

- À cette charge, `http-log` et `fluent-bit` n'ont pas pu tout envoyer : des entrées de journal ont été perdues. Les
  requêtes n'ont pas été touchées.
- La mémoire est restée stable. Dix minutes, c'est trop court pour exclure une fuite lente. Des tests plus longs suivront.

### Des délais dépassés que le générateur de charge invente

wrk 4.1.0 lit l'horloge de la machine. Quand cette horloge recule, wrk compte des délais dépassés qui n'ont pas eu lieu. Cette fois,
nous avons noté tous les sauts de l'horloge :

- Dans une autre mesure de cette session, un tour a compté 63 délais dépassés. L'horloge a reculé de 2,7 ms pendant ce tour.
- Le premier test d'endurance a compté 7 délais dépassés sur 19,1 millions de requêtes. L'horloge a reculé de 2,9 ms pendant ce
  test. wrk ne date pas ses erreurs : le lien est donc très probable, pas prouvé.
- Pour le second, nous avons donné à wrk une horloge qui ne recule jamais : aucun délai dépassé sur 19,1 millions de requêtes.

Les 250 délais dépassés publiés pour la 0.3.0 ont très probablement la même cause, et les 251 erreurs de la 0.2.0 sans doute aussi.
Nous avions aussi écrit que la réponse la plus lente avait pris 6,1 ms : cela ne prouvait rien, car wrk exclut les délais dépassés de
ce chiffre.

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
