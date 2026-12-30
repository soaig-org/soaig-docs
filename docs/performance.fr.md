---
title: "Performance de l'API Gateway : débit et latence"
description: "Combien de requêtes Soaig 0.5.0 sert sur un et quatre CPU, avec et sans HTTPS, sa latence, le coût de son WAF, et les commandes pour refaire la mesure."
---

# Performance et stabilité

Sur un CPU, Soaig 0.5.0 sert environ 73 000 requêtes par seconde sans plugin, et 59 000 avec un quota et une clé d'API. Les
conditions et les limites de ce test sont plus bas : lisez-les avec les chiffres.
[HTTPS](#avec-https) et le [WAF](#limpact-du-waf) sont mesurés à part.

Le calculateur de la page [Dimensionner votre infrastructure](sizing.md) traduit ces chiffres en gateways, en CPU et en mémoire pour votre trafic.

## Débit et latence

<!-- diagram: performance -->

| Scénario | 1 CPU, req/s | 1 CPU, p99 | 4 CPU, req/s | 4 CPU, p99 |
| --- | --- | --- | --- | --- |
| 1 route | 74 111 | 1,3 ms | 145 802 | 2,6 ms |
| 100 routes | 72 738 | 1,3 ms | 142 104 | 2,5 ms |
| 100 routes, quota | 64 405 | 1,5 ms | 131 598 | 2,9 ms |
| 100 routes, quota, clé d'API | 58 733 | 1,7 ms | 125 205 | 3,1 ms |

Médiane de 3 tours de 15 secondes, dans la nuit du 23 au 24 décembre 2026. Aucune erreur. Sur un CPU, le tour le plus lent et le plus
rapide diffèrent de 2 à 6 % : les petits écarts ne veulent rien dire.

### Comparé à Soaig 0.4.0

Dans les mêmes tours, chaque version passant en premier à son tour :

| Scénario | 0.4.0, 1 CPU | 0.5.0, 1 CPU | 0.4.0, 4 CPU | 0.5.0, 4 CPU |
| --- | --- | --- | --- | --- |
| 1 route | 75 529 | 74 111 (-2 %) | 146 913 | 145 802 (-1 %) |
| 100 routes | 71 823 | 72 738 (+1 %) | 142 401 | 142 104 (0 %) |
| 100 routes, quota | 63 613 | 64 405 (+1 %) | 132 149 | 131 598 (0 %) |
| 100 routes, quota, clé d'API | 56 481 | 58 733 (+4 %) | 127 085 | 125 205 (-1 %) |

Ces écarts restent dans la variation d'un tour à l'autre : le test ne montre pas de différence. Sous cette charge, une gateway en 0.5.0
prend quelques mégaoctets de plus : 37 à 43 Mo au lieu de 33 à 38 Mo avec un CPU, 80 à 87 Mo au lieu de 75 à 81 Mo avec quatre.

### La version 0.11.0 face à la 0.10.0

Les deux versions dans les mêmes tours, sur la même machine. En requêtes par seconde :

| Cas | 0.10.0, 1 CPU | 0.11.0, 1 CPU | 0.10.0, 4 CPU | 0.11.0, 4 CPU |
| --- | --- | --- | --- | --- |
| Réponse minuscule, en HTTP | 61 759 | 62 565 (+1 %) | 137 683 | 136 510 (-1 %) |
| Journal d'accès actif | 53 916 | 53 949 (0 %) | 117 529 | 119 390 (+2 %) |
| HTTPS, connexions gardées | 58 364 | 57 415 (-2 %) | 125 667 | 125 483 (0 %) |
| HTTPS, une nouvelle connexion à chaque fois | 5 170 | 4 987 (-4 %) | 16 982 | 17 070 (+1 %) |
| Quota | 53 125 | 52 902 (0 %) | 125 190 | 124 763 (0 %) |
| Quota et clé d'API | 50 478 | 49 483 (-2 %) | 120 030 | 119 521 (0 %) |
| `jwt`, toujours le même jeton | 42 760 | 42 633 (0 %) | 113 894 | 112 091 (-2 %) |
| `pricing` avec un budget | 55 936 | 55 075 (-2 %) | 128 078 | 127 166 (-1 %) |
| `waf`, `GET` | 13 390 | 13 340 (0 %) | 50 092 | 49 625 (-1 %) |
| `waf`, `POST` de 10 objets | 3 296 | 3 287 (0 %) | 12 038 | 11 985 (0 %) |
| Réponses de 1 Mo | 2 292 | 2 289 (0 %) | 10 822 | 10 841 (0 %) |

**Le HTTPS perd 3,6 % sur un CPU quand chaque requête ouvre une nouvelle connexion**, même sans TLS mutuel. Mesurée de nouveau en 7 tours, la
0.11.0 est derrière à chacun. La perte n'apparaît pas sur quatre CPU, ni quand les clients gardent leurs connexions.

Les autres écarts restent dans la variation d'un tour à l'autre. Sans plugin, mesurée de nouveau en 7 tours, la 0.11.0 est 1 % plus bas sur un
CPU : une petite perte est possible. L'image allégée ne change rien au débit.

Sous charge pendant 10 minutes, avec 189 changements de configuration, la gateway n'a fait aucune erreur et sa mémoire est passée de 65 à 67 Mo.

#### Le coût du TLS mutuel

100 routes sans plugin, en 0.11.0, avec ou sans vérification du [certificat du client](operations.md#tls-mutuel-mtls). En requêtes par seconde :

| Connexions | CPU | HTTPS | TLS mutuel |
| --- | --- | --- | --- |
| Gardées | 1 | 58 735 | 57 202 (-3 %) |
| Gardées | 4 | 126 481 | 125 029 (-1 %) |
| Une nouvelle pour chaque requête | 1 | 5 135 | 3 288 (-36 %) |
| Une nouvelle pour chaque requête | 4 | 17 172 | 11 594 (-32 %) |

La gateway vérifie le certificat à l'ouverture de la connexion. Le coût est donc faible pour les clients qui gardent leurs connexions, et prend
environ un tiers du débit pour ceux qui en ouvrent une à chaque requête. Les certificats sont en ECDSA P-256, signés directement par l'autorité :
des clés RSA ou une chaîne plus longue donneraient d'autres chiffres.

Médiane de 3 tours de 10 secondes, 5 pour le WAF et le TLS mutuel, le 29 décembre 2026, avec des images construites sur le Mac pour arm64. Aucune
erreur dans ces tableaux. Le journal d'accès est coupé, sauf sur sa ligne. Les nouveaux plugins, le TLS mutuel vers un service et amd64 ne sont
pas mesurés.

### La version 0.10.0 face à la 0.9.0

Les deux versions dans les mêmes tours, sur la même machine. En requêtes par seconde :

| Cas | 0.9.0, 1 CPU | 0.10.0, 1 CPU | 0.9.0, 4 CPU | 0.10.0, 4 CPU |
| --- | --- | --- | --- | --- |
| Réponse minuscule, en HTTP | 58 313 | 59 081 (+1 %) | 135 121 | 135 036 (0 %) |
| Journal d'accès actif | 53 094 | 53 547 (+1 %) | 115 934 | 117 044 (+1 %) |
| HTTPS, connexions gardées | 56 911 | 55 218 (-3 %) | 124 265 | 123 982 (0 %) |
| Quota | 53 924 | 55 582 (+3 %) | 122 956 | 122 583 (0 %) |
| Quota et clé d'API | 48 496 | 49 017 (+1 %) | 117 840 | 117 800 (0 %) |
| `jwt`, toujours le même jeton | 43 375 | 41 919 (-3 %) | 110 432 | 110 800 (0 %) |
| `pricing` avec un budget | 56 107 | 56 559 (+1 %) | 125 987 | 127 119 (+1 %) |
| `waf`, `GET` | 13 249 | 13 285 (0 %) | 49 054 | 49 224 (0 %) |
| `waf`, `POST` de 10 objets | 3 120 | 3 274 (+5 %) | 11 396 | 11 904 (+4 %) |
| Réponses de 1 Mo | 2 386 | 2 285 (-4 %) | 10 617 | 10 590 (0 %) |

**Le recul du WAF dans la 0.9.0 a disparu.** Son moteur est le même, compilé avec Rust 1.98 au lieu de 1.99. La version 0.10.0 était devant à
chacun des 5 tours, sur un CPU et sur quatre.

Les autres écarts restent dans la variation d'un tour à l'autre. Les trois plus grands reculs sur un CPU diminuent quand on les mesure de nouveau
en 7 tours : 1 % pour HTTPS, 2 % pour `jwt` et 2 % pour les réponses de 1 Mo. La réponse minuscule en HTTP est alors 2 % plus bas sur un CPU : une
petite perte y est possible. Sur quatre CPU, le test n'en montre pas.

Sous charge pendant 10 minutes, avec 188 changements de configuration, la gateway n'a fait aucune erreur et sa mémoire n'a pas grandi.

Médiane de 3 tours de 10 secondes, 5 pour le WAF, le 28 décembre 2026, avec des images construites sur le Mac pour arm64. Aucune erreur dans ce
tableau. Le journal d'accès est coupé, sauf sur sa ligne. `redirect`, la Gateway API et amd64 ne sont pas mesurés.

### La version 0.9.0 face à la 0.8.0

Les deux versions dans les mêmes tours, sur la même machine. En requêtes par seconde :

| Cas | 0.8.0, 1 CPU | 0.9.0, 1 CPU | 0.8.0, 4 CPU | 0.9.0, 4 CPU |
| --- | --- | --- | --- | --- |
| Réponse minuscule, en HTTP | 60 725 | 59 316 (-2 %) | 136 750 | 135 745 (-1 %) |
| Journal d'accès actif | 53 089 | 53 529 (+1 %) | 119 104 | 117 556 (-1 %) |
| HTTPS, connexions gardées | 57 656 | 55 518 (-4 %) | 127 083 | 125 332 (-1 %) |
| Quota | 52 883 | 53 771 (+2 %) | 123 766 | 124 272 (0 %) |
| Quota et clé d'API | 50 607 | 51 019 (+1 %) | 119 652 | 118 743 (-1 %) |
| `jwt`, toujours le même jeton | 43 156 | 42 650 (-1 %) | 111 854 | 112 031 (0 %) |
| `pricing` avec un budget | 54 632 | 54 260 (-1 %) | 127 663 | 127 707 (0 %) |
| `waf`, `GET` | 13 838 | 13 521 (-2 %) | 50 218 | 49 809 (-1 %) |
| `waf`, `POST` de 10 objets | 3 221 | 3 072 (-5 %) | 12 007 | 11 480 (-4 %) |
| Réponses de 1 Mo | 2 340 | 2 312 (-1 %) | 10 716 | 10 530 (-2 %) |

**Le WAF inspecte environ 4 % de requêtes JSON en moins.** Les règles et le moteur sont les mêmes : la cause est la nouvelle version du
compilateur, Rust 1.99. Le même code compilé avec Rust 1.97 retrouve le débit de la 0.8.0. Le reste ne dépasse pas la variation habituelle d'un
tour à l'autre : mesuré de nouveau en 7 tours, le HTTPS sur un CPU est 1 % plus bas.

Médiane de 3 tours de 10 secondes, le 27 décembre 2026, avec des images construites sur le Mac pour arm64. Aucune erreur. Le journal d'accès est
coupé, sauf sur sa ligne. Les nouveaux plugins et amd64 ne sont pas mesurés.

### La version 0.8.0 est aussi rapide que la 0.7.0

Les deux versions dans les mêmes tours, sur la même machine. En requêtes par seconde :

| Cas | 0.7.0, 1 CPU | 0.8.0, 1 CPU | 0.7.0, 4 CPU | 0.8.0, 4 CPU |
| --- | --- | --- | --- | --- |
| Réponse minuscule, en HTTP | 60 078 | 61 547 (+2 %) | 135 625 | 136 573 (+1 %) |
| Journal d'accès actif | 53 540 | 52 585 (-2 %) | 118 565 | 118 406 (0 %) |
| HTTPS, connexions gardées | 57 453 | 57 013 (-1 %) | 126 565 | 126 212 (0 %) |
| Quota | 55 087 | 52 317 (-5 %) | 125 121 | 124 688 (0 %) |
| Quota et clé d'API | 50 107 | 50 900 (+2 %) | 120 138 | 119 156 (-1 %) |
| `jwt`, toujours le même jeton | 41 484 | 41 969 (+1 %) | 111 291 | 111 285 (0 %) |
| `waf`, `GET` | 13 721 | 13 741 (0 %) | 50 163 | 50 049 (0 %) |
| Réponses de 1 Mo | 2 374 | 2 408 (+1 %) | 10 407 | 10 746 (+3 %) |

Le quota seul est 5 % plus bas sur un CPU. Mesuré de nouveau en 7 tours sur le code final, l'écart tombe à 1 % : c'était la variation d'un tour
à l'autre. La mémoire est la même à quelques mégaoctets près. Les nouvelles conditions des règles du WAF ne coûtent rien à qui ne s'en sert pas.

Médiane de 3 tours de 10 secondes, le 26 décembre 2026, avec des images construites sur le Mac peu avant la version finale. Aucune erreur. Le
journal d'accès est coupé, sauf sur sa ligne. L'Ingress Kubernetes n'est pas mesuré.

### La version 0.7.0 est aussi rapide que la 0.6.0

Les deux versions dans les mêmes tours, sur la même machine. En requêtes par seconde :

| Cas | 0.6.0, 1 CPU | 0.7.0, 1 CPU | 0.6.0, 4 CPU | 0.7.0, 4 CPU |
| --- | --- | --- | --- | --- |
| Réponse minuscule, en HTTP | 60 162 | 60 714 (+1 %) | 136 953 | 137 302 (0 %) |
| Journal d'accès actif | 54 046 | 53 783 (0 %) | 118 910 | 119 325 (0 %) |
| HTTPS, connexions gardées | 57 862 | 57 515 (-1 %) | 125 950 | 126 732 (+1 %) |
| Réponses de 1 Mo | 2 520 | 2 442 (-3 %) | 9 669 | 9 734 (+1 %) |
| `jwt`, toujours le même jeton | 44 752 | 42 228 (-6 %) | 112 698 | 112 334 (0 %) |
| `pricing`, sans budget | 59 866 | 58 149 (-3 %) | 135 509 | 133 097 (-2 %) |

Les écarts de 3 et 6 % sur un CPU, pour les réponses de 1 Mo et `jwt`, ne se retrouvent pas sur quatre CPU : nous y voyons la variation d'un
tour à l'autre. `pricing` est 2 à 3 % plus bas sur les deux. Cas par cas, la mémoire est la même à 3 Mo près.

La nouveauté a un prix : avec un [budget](plugins/traffic.md#cost-budget) qui refuse les appels, `pricing` sert 5 à 6 % de requêtes en moins
que sans budget : 54 419 par seconde sur un CPU et 126 364 sur quatre. La gateway lisait un fichier : l'échange avec le control plane n'est pas
mesuré.

Médiane de 3 tours de 10 secondes, le 25 décembre 2026, avec des images construites sur le Mac. Aucune erreur. Le journal d'accès est coupé,
sauf sur sa ligne.

### Ce que change la version 0.6.0

La version 0.6.0 est comparée à la 0.5.0 dans les mêmes tours, sur la même machine. Les autres tableaux de cette page sont ceux de la 0.5.0.
En requêtes par seconde :

| Cas | 0.5.0, 1 CPU | 0.6.0, 1 CPU | 0.5.0, 4 CPU | 0.6.0, 4 CPU |
| --- | --- | --- | --- | --- |
| Journal d'accès actif | 41 078 | 53 550 (+30 %) | 96 036 | 118 916 (+24 %) |
| Réponses de 64 Ko | 13 464 | 30 530 (×2,3) | 44 908 | 82 215 (×1,8) |
| Réponses de 1 Mo | 880 | 2 337 (×2,7) | 3 587 | 10 224 (×2,9) |
| `jwt`, toujours le même jeton | 27 184 | 41 587 (+53 %) | 83 565 | 110 656 (+32 %) |
| `jwt`, un jeton différent à chaque fois | 26 718 | 24 265 (-9 %) | 81 364 | 77 351 (-5 %) |
| Réponses de 1 Ko, en HTTP | 64 914 | 60 120 (-7 %) | 144 028 | 140 348 (-3 %) |

La gateway lit maintenant les réponses par plus gros morceaux. Les grosses vont beaucoup plus vite, et les petites coûtent un peu plus. En
HTTPS, le débit baisse de 0 à 3 %.

Médiane de 3 tours de 10 secondes, le 24 décembre 2026, avec des images construites sur le Mac. Aucune erreur. Le journal d'accès est coupé,
sauf sur sa ligne.

## Avec HTTPS

Le même test avec 100 routes et sans plugin. Le chiffrement coûte peu. Ouvrir une connexion coûte cher :

| Clients | 1 CPU, req/s | 1 CPU, p99 | 4 CPU, req/s | 4 CPU, p99 |
| --- | --- | --- | --- | --- |
| Connexions gardées, HTTP | 66 610 | 1,4 ms | 149 568 | 2,5 ms |
| Connexions gardées, HTTPS | 59 452 | 1,5 ms | 133 755 | 2,7 ms |
| Une nouvelle connexion par requête, HTTP | 40 483 | 2,2 ms | 119 304 | 6,9 ms |
| Une nouvelle connexion par requête, HTTPS | 5 269 | 12 ms | 17 176 | 27 ms |

- **Sur des connexions qui restent ouvertes**, HTTPS prend 6 à 11 % du débit, avec ou sans quota et clé d'API.
- **Avec une nouvelle connexion par requête**, la négociation TLS divise le débit par 6 à 8. Laissez vos clients garder leurs connexions.
- Le p99 part de l'envoi de la requête. Sur une nouvelle connexion, le client attend aussi la négociation, qui n'est pas dans ce chiffre.
- En HTTPS sur des connexions qui restent ouvertes, la 0.5.0 sert 97 % du débit de la 0.4.0 sur un CPU, et 99 % sur quatre.

Médiane de 3 tours de 12 secondes, en TLS 1.3 avec un certificat ECDSA P-256. Aucune erreur. Le générateur de charge avait plus de CPU
que dans le test du haut : ne comparez pas les deux tableaux. Un certificat RSA de 2048 bits coûte plus cher : sur la 0.4.0, la gateway
ouvrait environ trois fois moins de connexions avec lui.

## Conditions et limites

### Conditions

| Élément | Valeur |
| --- | --- |
| Machine | Mac mini, Apple M5 Pro à 15 cœurs, 24 Go de mémoire, macOS 27.2.1 |
| Docker | Docker Desktop 4.102.0, machine virtuelle avec 15 CPU et 8,3 Go, Linux arm64 |
| Gateway | Soaig 0.5.0, construite sur le Mac depuis son code source. L'image de la 0.4.0 vient de Docker Hub |
| Un CPU | Un CPU et un worker pour la gateway, un CPU pour l'API de test, deux pour le générateur de charge, 64 connexions |
| Quatre CPU | Quatre CPU et quatre workers pour la gateway, quatre CPU pour l'API de test, sept pour le générateur de charge, 256 connexions |
| Charge | wrk 4.1.0, requêtes `GET` en HTTP avec une minuscule réponse JSON |
| Réglages de Soaig | Fichier déclaratif, journaux d'accès coupés, quota compté sur le nœud |

Entre les étapes du test, le processeur du Mac était inactif à 95 % ou plus.

### Ce que ces chiffres ne disent pas

- **Ne prenez pas ces chiffres pour ceux de votre serveur.** Docker tourne dans une machine virtuelle sur ce Mac, et le générateur de
  charge partage l'ordinateur avec la gateway.
- Les réponses sont minuscules et immédiates. Vos API sont plus lentes, et ce sont elles qui limiteront le plus souvent.
- Les gros corps, HTTP/2, les API lentes, amd64, les tests longs, gRPC et les plugins LLM et MCP ne sont pas mesurés.
- Nous avons écrit Soaig et ce banc de mesure. Lancez-le vous-même, et
  [dites-nous](https://github.com/soaig-org/soaig-core/issues) ce que vous trouvez.

### Refaire la mesure

Docker suffit. Les [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) écrivent la configuration.
`run.sh` mesure aussi une autre gateway, comme référence :

```bash
git clone --branch v0.5.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.5.0 bench/run.sh 15 3
```

Pour quatre CPU, sur une machine qui en a 15, puis pour HTTPS :

```bash
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256 \
  SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.5.0 bench/run.sh 15 3
UPSTREAM_CPUS=1,2 LOAD_CPUS=3-8 SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.5.0 bench/tls.sh 12 3
```

## L'impact du WAF

Le [WAF](plugins/security.md#waf) lit chaque requête avec des centaines de règles, ce qui prend du temps de calcul. C'est le plugin le plus
coûteux que nous avons mesuré : voici la même gateway sans lui, puis avec lui.

<!-- diagram: performance-waf -->

### À pleine charge

Avec 64 connexions, c'est le processeur de la gateway qui limite. Sur un CPU :

| Requête | Sans, req/s | Avec, req/s | Divisé par | Sans, p99 | Avec, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 64 580 | 13 669 | 4,7 | 1,46 ms | 6,7 ms |
| `POST`, 1 objet | 63 816 | 9 153 | 7,0 | 1,52 ms | 10 ms |
| `POST`, 10 objets | 57 541 | 3 291 | 17,5 | 1,66 ms | 25 ms |

Sur quatre CPU, avec 64 connexions aussi :

| Requête | Avec, req/s | Avec, p99 |
| --- | --- | --- |
| `GET` | 51 398 | 4,2 ms |
| `POST`, 1 objet | 33 705 | 4,8 ms |
| `POST`, 10 objets | 11 843 | 6,9 ms |

Nous ne donnons pas de rapport sur quatre CPU : sans WAF, le résultat dépend trop du générateur de charge. Le même `GET` est passé de
128 161 à 247 454 requêtes par seconde entre deux de nos tests.

### À faible charge

Avec une requête à la fois, sur un CPU, voici ce que le WAF ajoute à chaque requête. Le p99 du dessus est surtout le temps où les
requêtes attendent un processeur occupé :

| Requête | Sans, médiane | Avec, médiane | Sans, p99 | Avec, p99 |
| --- | --- | --- | --- | --- |
| `GET` | 0,08 ms | 0,13 ms | 0,10 ms | 0,19 ms |
| `POST`, 1 objet | 0,07 ms | 0,17 ms | 0,11 ms | 0,25 ms |
| `POST`, 10 objets | 0,07 ms | 0,37 ms | 0,11 ms | 0,52 ms |

### Un moteur plus rapide depuis la 0.5.0

La version 0.5.0 remplace le moteur du WAF, Coraza, par un moteur en Rust. Sur un CPU avec 64 connexions, il sert 4 à 11 fois plus
de requêtes, sur la même machine à quelques heures d'écart :

<!-- diagram: waf-engine -->

| Requête | Avant, req/s | Après, req/s | Fois | Avant, p99 | Après, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET` | 3 157 | 11 759 | 3,7 | 56 ms | 10 ms |
| `POST`, 1 objet | 1 399 | 8 072 | 5,8 | 100 ms | 14 ms |
| `POST`, 10 objets | 274 | 3 057 | 11,2 | 316 ms | 47 ms |

La version 0.6.0 va un peu plus loin. Dans les mêmes tours que la 0.5.0, elle sert 7 à 16 % de requêtes en plus sur un CPU, et 3 à 8 % sur
quatre. Sur un CPU, le p99 d'un `POST` de 10 objets passe de 48 à 26 ms. La mémoire de son moteur n'augmente plus avec le nombre de connexions.

### Ce qu'il faut en faire

- Ce qui compte est le nombre de valeurs à inspecter : un long corps JSON coûte plus qu'un court.
- Activez-le sur les routes qui en ont besoin. Une route sans le plugin ne passe pas par le moteur.
- Donnez plus de CPU à la gateway.

Médiane de 3 tours de 10 secondes, le 24 décembre 2026, sur la même machine que plus haut, avec le plugin en mode
`block` et ses autres réglages par défaut. Quatre CPU veut dire quatre workers. Aucune requête n'a échoué. La pleine charge est mesurée avec le moteur de
la 0.6.0, sur une gateway construite juste avant cette version, et la faible charge avec la 0.5.0 : à une connexion, les deux prennent le même temps. Dix minutes avec le WAF
à pleine charge n'ont donné aucune erreur. Les attaques et les gros corps ne sont pas mesurés.

Pour refaire la mesure. Ce script donne un fil au générateur de charge, contre deux et sept dans nos tests à pleine charge. Vos
résultats seront donc différents :

```bash
git clone --branch v0.6.0 https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/gateway.Dockerfile -t soaig-gateway .
docker build -f docker/bench.Dockerfile -t soaig-bench .
UPSTREAM_CPUS=1,2 LOAD_CPUS=3,4 bench/waf.sh 10 3
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 WORKERS=4 bench/waf.sh 10 3
```

## Le coût de deux autres plugins

Médiane de 3 tours de 10 secondes, sur la même machine :

- **[`geoip`](plugins/security.md#geoip)** prend 7 % du débit avec un CPU et 5 % avec quatre, quand il refuse un pays et ajoute celui
  du client dans un en-tête.
- **[`data-mapper`](plugins/transformation.md#data-mapper)** dépend du filtre et de la taille du document. Ici, un filtre réécrit
  chaque objet de la requête, et un autre la réponse, sur un CPU :

| Requête | Sans, req/s | Avec, req/s | Divisé par | Sans, p99 | Avec, p99 |
| --- | --- | --- | --- | --- | --- |
| `GET`, réponse transformée | 69 739 | 20 496 | 3,4 | 1,3 ms | 5,3 ms |
| `POST`, 1 objet | 68 030 | 15 466 | 4,4 | 1,4 ms | 6,2 ms |
| `POST`, 10 objets | 64 094 | 9 271 | 6,9 | 1,4 ms | 9,2 ms |

## Endurance

Avec neuf plugins, des quotas partagés dans Valkey et une nouvelle configuration toutes les 3 secondes environ, Soaig
a servi 20 millions de requêtes en 10 minutes, sans erreur.

| Mesure | Résultat |
| --- | --- |
| Débit, 2 workers | 33 492 requêtes par seconde |
| Latence | 0,9 ms en médiane, 2,9 ms au p99 |
| Changements de configuration | 189 |
| Mémoire privée des workers | 62 Mo en début de test, 63 Mo à la fin |

Le même test avec la 0.7.0, puis avec la 0.8.0, a donné 32 618 puis 33 600 requêtes par seconde et aucune erreur, avec 63 Mo du début à la fin.
Avec la 0.9.0, il a donné 32 727 requêtes par seconde et aucune erreur, avec 64 Mo en début de test et 65 Mo à la fin.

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
