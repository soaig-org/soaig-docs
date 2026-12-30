---
title: "Une API Gateway testée comme un produit industriel"
description: "Charge, pannes provoquées, endurance, couverture : ce que chaque version de Soaig doit réussir avant sa publication, avec les chiffres et les limites."
---

# Testé comme un produit industriel

Une gateway est devant toutes vos API : si elle tombe, tout tombe. Chaque version de Soaig passe donc les mêmes épreuves avant d'être
publiée. Voici lesquelles, avec les résultats de la 0.11.0 et l'endroit où les vérifier.

<div class="soaig-facts" markdown>
<div markdown="span">**136 000 requêtes/s** sur quatre CPU, [mesurées sans erreur](performance.md#la-version-0110-face-a-la-0100)</div>
<div markdown="span">**45 pannes** provoquées, deux fois chacune, avant la publication</div>
<div markdown="span">**Plus de 97 %** du code de la gateway et du control plane exécuté par les tests</div>
</div>

## De fortes charges, à chaque version

Avant chaque version, un tir de performance la compare à la précédente, sur la même machine et dans les mêmes tours. Un recul se voit
donc avant la publication, et la page [Performance et stabilité](performance.md) donne les résultats, reculs compris.

- **Débit** : environ 60 000 requêtes par seconde sur un CPU et 136 000 sur quatre, sans plugin.
- **Avec le WAF** : 13 000 requêtes `GET` inspectées par seconde sur un CPU, et 49 000 sur quatre.
- **Sous charge pendant 10 minutes**, avec 189 changements de configuration : aucune erreur, et une mémoire passée de 65 à 67 Mo.

Un exemple : ce tir a montré que le WAF de la 0.9.0 inspectait environ 4 % de requêtes JSON en moins, et la 0.10.0 l'a corrigé. Dans la 0.11.0,
il montre une perte de 3,6 % en HTTPS sur un CPU, quand chaque requête ouvre une nouvelle connexion.

## Des pannes provoquées

Un [test de chaos](https://github.com/soaig-org/soaig-core/tree/main/tests/chaos) casse deux gateways et tout ce qui les entoure, dans un
ordre au hasard et jusqu'à trois pannes à la fois. Pendant ce temps, des clients vérifient chaque réponse.

<!-- diagram: faults -->

Il connaît 45 pannes : réseau coupé ou lent, processus tués ou figés, disque plein, serveurs qui ne répondent plus, 2 000 clients qui
ne finissent jamais leur requête. Après chacune, tout doit remarcher comme avant.

**Sans ce test réussi, rien n'est publié** : les images ne partent qu'après lui. Pour la 0.11.0, chaque panne a été provoquée deux fois,
en 47 étapes. Le résultat est [public](https://github.com/soaig-org/soaig-core/actions/runs/52641874991).

## Une heure de charge chaque nuit

[Chaque nuit](https://github.com/soaig-org/soaig-core/actions/workflows/endurance.yml), Soaig sert une heure de trafic pendant que sa
configuration change sans arrêt. Une seule requête perdue, ou une mémoire qui grossit, et le test échoue.

Le 29 décembre 2026, il a servi environ 29 millions de requêtes sur une machine de GitHub, sans erreur. La mémoire des workers est
passée de 69 à 70 Mo.

## Une couverture de test élevée

La part des lignes de code que les tests exécutent, relevée dans les contrôles de la 0.11.0 :

| Partie | Couverture | Minimum exigé |
| --- | --- | --- |
| Gateway et plugins, en Lua | 99,8 % | 99 % |
| Control plane, agent et `soaigctl`, en Go | 97,8 % | 97 % |
| Moteur du WAF, en Rust | 98,9 % | 97 % |
| Moteur de `data-mapper`, en Rust | 97,7 % | 97 % |

Sous le minimum, le changement est refusé. Les points d'entrée des programmes et le code généré ne comptent pas : ce sont les tests
d'intégration qui les exécutent.

## Avant chaque publication

- **Les images testées sont les images publiées.** Elles sont construites et testées sur amd64 et sur arm64, puis copiées telles quelles.
- **Elles sont signées**, et [analysées chaque jour](security.md#du-code-a-vos-serveurs) pour y chercher des vulnérabilités connues.
- **Tout est refaisable** : les tests, leurs commandes et leurs résultats sont dans
  [soaig-core](https://github.com/soaig-org/soaig-core).

## Ce que ces tests ne prouvent pas

**Soaig n'est pas prêt pour la production avant la version 1.0.** Ces épreuves préparent cette version, elles ne la remplacent pas.

- L'endurance dure une heure. L'objectif de la 1.0 est de [24 heures](performance.md#objectifs-de-stabilite).
- Les tirs de performance sont faits sur un seul Mac, en arm64. Vos chiffres seront différents.
- Le WAF refuse ce qu'il n'a pas le temps d'inspecter. Avec 5 000 connexions, c'est le cas de beaucoup de requêtes `POST` sur un CPU. Sur
  quatre, c'était moins de 0,1 % des requêtes `GET`.
- Le test de chaos ne couvre pas Kubernetes ni une panne du DNS.
- Aucun tiers n'a [audité](security.md#limites-connues) Soaig.
