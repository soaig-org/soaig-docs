---
title: "Soaig : API Gateway, AI Gateway et WAF open source"
description: "Soaig est une AI Gateway open source et minimaliste : une seule porte pour vos API, avec WAF, authentification, quotas et outils MCP pour les agents IA."
hide: [navigation, toc]
---

<div class="soaig-hero" markdown>
<div class="soaig-hero__text" markdown>

**So** **AI** **G**ateway
{ .soaig-meaning }

# Toutes vos API.<br><span class="soaig-glow">Une seule porte.</span>

Soaig est la 3A Gateway minimaliste : **API / AI / APP**. D'abord une API Gateway qui tient ses promesses, avec un
pare-feu applicatif à l'intérieur, puis les mêmes règles pour vos agents IA.

[Essayer Soaig](getting-started.md){ .md-button .md-button--primary }
[Voir le code](https://github.com/soaig-org/soaig-core){ .md-button }

Open source. Version 0.6 à essayer, pas prête pour la production avant la 1.0.
{ .soaig-hero__status }

</div>

<!-- diagram: one-door -->

</div>

<div class="soaig-facts" markdown>
<div markdown="span">**1 conteneur** et un fichier suffisent pour démarrer</div>
<div markdown="span">**0 base de données** sur le chemin d'une requête</div>
<div markdown="span">**100 % open source** sans édition payante</div>
</div>

<div class="soaig-section" markdown>

## Un pare-feu applicatif, à l'intérieur

Injections SQL, scripts, chemins détournés : avec les règles de l'OWASP et un moteur en Rust, la gateway arrête les attaques avant
qu'elles n'atteignent vos API. Commencez par détecter, lisez ce qu'il trouve dans le portail, puis bloquez.

<!-- screenshot: attacks | Les attaques sur une API : les règles les plus touchées, et les dernières requêtes suspectes -->

[Découvrir le WAF](waf.md){ .soaig-more }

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

La gateway et le control plane pèsent environ 92 Mo à télécharger, à eux deux.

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

Un script lance Soaig avec Docker, à côté d'une API de test qui a déjà sa clé, son quota et ses
métriques. À vous ensuite : un fichier YAML dans Git, ou l'Admin API.

[Suivre le guide](getting-started.md){ .soaig-more }

</div>
<div markdown>

```bash
git clone https://github.com/soaig-org/soaig-core
cd soaig-core && ./start.sh
curl -H 'X-API-Key: demo-key-do-not-use-in-production' \
  http://localhost:8000/orders/42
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
