---
title: "Soaig : API Gateway, AI Gateway et WAF open source"
description: "N'empilez plus un WAF, un API Manager et une LLM Gateway : Soaig les réunit dans un seul outil, gratuit et open source."
hide: [navigation, toc]
---

<div class="soaig-hero" markdown>
<div class="soaig-hero__text" markdown>

**So** **AI** **G**ateway
{ .soaig-meaning }

# N'empilez plus vos outils.<br><span class="soaig-glow">Un seul suffit.</span>

Un WAF, un API Manager, une LLM Gateway : avec Soaig, tout est là, **gratuitement, dans un seul et même outil**.

[Essayer Soaig](getting-started.md){ .md-button .md-button--primary }
[Essayer la démo](https://demo.soaig.org/){ .md-button }

[Open source](https://github.com/soaig-org/soaig-core). Version 0.10 à essayer, pas prête pour la production avant la 1.0.
{ .soaig-hero__status }

</div>

<!-- diagram: one-tool -->

</div>

<div class="soaig-facts" markdown>
<div markdown="span">**[60 000 requêtes/s](#performance)** sur un seul CPU</div>
<div markdown="span">**[Une marketplace](#marketplace)** de plugins signés</div>
<div markdown="span">**[100 % open source](#open-source)** sans édition payante</div>
</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

3A Gateway : API, APP, AI
{ .soaig-tag }

## Toutes vos API. Une seule porte.

Soaig est la gateway minimaliste : **API Gateway + APP Gateway + AI Gateway + WAF**. D'abord une API Gateway qui tient ses
promesses, avec un pare-feu applicatif à l'intérieur, puis les mêmes règles pour vos agents IA.

[Voir les fonctionnalités](features.md){ .soaig-more }

</div>

<!-- diagram: one-door -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## Rapide, sur un seul CPU { #performance }

Soaig sert environ 60 000 requêtes par seconde sur un CPU, et plus de 130 000 sur quatre. Le HTTPS n'en coûte que 7 à 8 %, quand les
connexions restent ouvertes.

Mesuré sur un Mac mini M5 Pro, avec des réponses minuscules et sans plugin. Votre serveur donnera d'autres chiffres : les commandes
pour refaire le test sont publiées.

[Voir toutes les mesures](performance.md){ .soaig-more } · [Dimensionner votre infrastructure](sizing.md){ .soaig-more }

</div>

<!-- diagram: throughput -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## Une marketplace de plugins { #marketplace }

Choisissez un plugin dans le portail : il s'installe sur toutes vos gateways, sans redémarrage et sans construire d'image. Chaque
paquet est signé, et chaque gateway vérifie sa signature.

Le catalogue contient les plugins officiels. Il s'ouvrira à la communauté avec la v1.0.

[Découvrir la marketplace](marketplace.md){ .soaig-more } · [Voir les plugins](plugins.md){ .soaig-more }

</div>

<!-- screenshot: marketplace | La marketplace dans le portail : les plugins disponibles, leur version et le bouton pour les installer -->

</div>

<div class="soaig-section" markdown>

## 100 % open source { #open-source }

Le portail, le pare-feu applicatif, l'authentification unique, les plugins IA : tout est là, sous licence Apache 2.0. Il n'y a ni édition
payante, ni fonction réservée.

<!-- diagram: repositories -->

[Participer au projet](https://github.com/soaig-org/.github/blob/main/CONTRIBUTING.md){ .soaig-more }

</div>

<div class="soaig-section" markdown>

## Un pare-feu applicatif, à l'intérieur

Injections SQL, scripts, chemins détournés : avec les règles de l'OWASP et un moteur en Rust, la gateway arrête les attaques avant
qu'elles n'atteignent vos API. Commencez par détecter, lisez ce qu'il trouve dans le portail, puis bloquez.

<!-- screenshot: attacks | Les attaques sur une API : les règles les plus touchées, et les dernières requêtes suspectes -->

[Découvrir le WAF](waf.md){ .soaig-more }

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

Security by design
{ .soaig-tag }

## Le chiffrement d'abord

Entre les gateways et le control plane, le chiffrement est toujours actif : TLS 1.3, un certificat des deux côtés, une configuration
signée. Devant vos API, les anciens chiffrements sont refusés.

L'échange des clés est déjà conçu pour résister aux ordinateurs quantiques, avec les clients récents.

[Voir comment Soaig est protégé](security.md){ .soaig-more }

</div>

<!-- diagram: encryption -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## Solide, parce qu'on le casse exprès

Avant chaque version, un test casse deux gateways et tout ce qui les entoure, dans un ordre au hasard. Pendant ce temps, des clients
vérifient chaque réponse. La version n'est publiée que s'ils voient ce qui est attendu.

Chaque nuit, Soaig sert aussi une heure de trafic pendant que sa configuration change sans arrêt. Une requête perdue, ou une mémoire qui
grossit, et le test échoue.

[Voir comment chaque version est testée](quality.md){ .soaig-more }

</div>

<!-- diagram: faults -->

</div>

<div class="soaig-facts" markdown>
<div markdown="span">**Plus de 97 %** du code Go et Lua est exécuté par les tests</div>
<div markdown="span">**[Les grands choix expliqués](https://github.com/soaig-org/soaig-core/tree/main/docs/adr)** en public, avec leurs raisons</div>
<div markdown="span">**[Des limites écrites](security.md#limites-connues)** et pas prêt pour la production avant la 1.0</div>
</div>

<div class="soaig-section" markdown>

## Arrêtez de reconstruire la même porte

Authentification, quotas, logs : sans gateway, chaque équipe les réécrit dans chaque service. Avec Soaig,
vous les réglez une fois, devant tous.

<div class="soaig-compare" markdown>
<div markdown>

**Sans gateway**

<!-- diagram: without -->

</div>
<div markdown>

**Avec Soaig**

<!-- diagram: with -->

</div>
</div>

[Pourquoi Soaig, pour un DSI et pour un développeur](why.md){ .soaig-more }

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## Léger par choix

Le cœur de Soaig reste petit : routes, répartition de charge, HTTPS. Le reste est un plugin, éteint tant que vous ne l'activez
pas, pour une API ou pour tout un workspace. Ce que vous n'utilisez pas ne s'exécute pas sur vos requêtes.

La gateway et le control plane pèsent environ 55 Mo à télécharger, à eux deux.

[Pourquoi Soaig reste léger](architecture.md#leger-par-choix){ .soaig-more }

</div>

<!-- diagram: minimal -->

</div>

<div class="soaig-section" markdown>

## Chaque requête montre patte blanche

Chaque contrôle est un plugin. Activez ceux dont vous avez besoin, pour une API ou pour toutes.
Votre code ne reçoit que les requêtes qui ont passé la porte.

<!-- diagram: request -->

[Voir les plugins](plugins.md){ .soaig-more }

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## Un pare-feu 4 à 11 fois plus rapide

Le WAF trouve les attaques décrites par les règles de l'OWASP et les refuse. Sur un CPU, son nouveau moteur, en
Rust, sert 4 à 11 fois plus de requêtes que le précédent. Il coûte encore une grande part du débit : activez-le là où il est utile.

Une adresse qui insiste peut être bannie, sur l'avis d'AbuseIPDB si vous le choisissez.

[Voir les mesures](performance.md#limpact-du-waf){ .soaig-more } · [Voir les bannissements](plugins/security.md#ban){ .soaig-more }

</div>

<!-- diagram: waf-engine -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## Une API protégée en quelques commandes

Un fichier lance Soaig avec Docker, et un lien crée votre compte. Trois réponses dans le portail publient ensuite votre
API, avec sa clé.

[Suivre le guide](getting-started.md){ .soaig-more }

</div>
<div markdown>

```bash
curl -fsSLO https://soaig.org/compose.yaml
docker compose up --detach --wait
docker compose exec control-plane soaig-control-plane admin-link
```

</div>
</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

## Le control plane s'arrête. Vos API continuent.

Chaque gateway garde sa configuration en mémoire et sur disque. Elle n'interroge aucune base de données
pour servir une requête, et change de configuration sans couper celles en cours.

[Découvrir l'architecture](architecture.md){ .soaig-more }

</div>

<!-- diagram: architecture -->

</div>

<div class="soaig-section" markdown>

## Vos outils, si vous le voulez

Soaig marche seul. Chaque intégration est optionnelle : branchez vos tableaux de bord, vos journaux ou votre fournisseur d'identité
le jour où vous en avez besoin.

<!-- diagram: integrations -->

[Brancher vos outils](integrations.md){ .soaig-more }

Les noms appartiennent à leurs propriétaires, qui ne parrainent ni ne recommandent Soaig.
{ .soaig-hub__notice }

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

AI Gateway
{ .soaig-tag }

## Vos API, prêtes pour les agents IA

Votre API REST devient un ensemble d'outils MCP, sans la réécrire. Vous choisissez ce que les agents
peuvent faire, avec les clés, les droits et les quotas que vous avez déjà.

[Voir l'AI Gateway](ai-gateway.md){ .soaig-more }

</div>

<!-- diagram: agent -->

</div>

<div class="soaig-section soaig-section--split" markdown>
<div markdown>

MCP Apps
{ .soaig-tag }

## Votre application, au cœur de la conversation

Avec MCP Apps, un agent ne répond plus seulement par du texte. Aujourd'hui, Soaig montre la réponse de votre API sous
forme de tableau ou de fiche, dans le chat. Ensuite, il ouvrira les interfaces que vous avez écrites.

[Découvrir MCP Apps](ai-gateway.md#mcp-apps){ .soaig-more }

</div>

<!-- diagram: app -->

</div>

<div class="soaig-section" markdown>

## Construit au grand jour, étape par étape

Un ouistiti, pas un gorille : un petit cœur qui fait bien son travail, et des plugins pour le reste.

<!-- diagram: roadmap -->

<!-- project-stats -->

</div>

<div class="soaig-final" markdown>

## Ouvrez la porte

Essayez-le sur votre machine, dites-nous ce qui manque.

[Essayer Soaig](getting-started.md){ .md-button .md-button--primary }
[:fontawesome-brands-discord: Rejoindre le Discord](https://discord.gg/WNWESv4jex){ .md-button }

</div>
