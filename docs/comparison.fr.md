---
title: "Soaig et les autres API Gateways open source"
description: "Soaig à côté de Kong, Apache APISIX, Traefik, Tyk, Higress et des gateways IA : ce que contient chaque version libre, et un benchmark que vous pouvez refaire."
---

# Soaig et les autres gateways

Beaucoup de gateways ont une version libre et une version payante. Cette page compare **ce que vous avez gratuitement** : les
fonctions de chaque version libre, puis [leur vitesse](#benchmark) sur la même machine.

Nous écrivons Soaig, gardez-le en tête en lisant cette page. Chaque réponse sur un autre produit vient de sa propre documentation ou
de son code source, au 24 décembre 2026, et les [sources](#sources) sont à la fin. Une erreur, une information périmée ?
[Dites-le-nous](https://github.com/soaig-org/soaig-docs/issues).

## En bref

- **Soaig contient l'administration** : le portail, les utilisateurs avec leurs rôles, la connexion unique et le journal d'audit sont dans la
  version gratuite, à côté d'un WAF, d'une LLM Gateway et de MCP. Dans les quatre API Gateways ci-dessous, les rôles et la connexion unique
  de l'interface sont payants ou absents.
- **Apache APISIX est le plus proche** pour les fonctions de la gateway elle-même. Il a plus de plugins que Soaig, dont OpenID Connect
  pour vos API.
- **Soaig est jeune.** Il ne sera pas prêt pour la production avant la [version 1.0](roadmap.md). Les autres sont utilisés en production
  aujourd'hui.

## API Gateways

**Payant** veut dire que la fonction existe, mais pas dans la version libre. **Non** veut dire que nous ne l'avons pas trouvée.

### L'essentiel

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| Licence | Apache 2.0 | Apache 2.0 | Apache 2.0 | MIT | MPL 2.0 |
| Dernière version libre | 0.7.0 | 3.9.5 | 3.21.0 | 3.8.3 | 5.17.0 |
| Prêt pour la production | Non, à partir de la 1.0 | Oui | Oui | Oui | Oui |
| Support commercial | Non | Avec la version payante | Par d'autres entreprises | Oui | Oui |
| Fonctionne avec un simple fichier | Oui | Oui | Oui | Oui | Non, il faut Redis |
| Base de données de l'administration | PostgreSQL | PostgreSQL | etcd | Aucune | Redis |

Kong corrige encore sa version 3.9, mais les versions à partir de la 3.10 n'existent que dans son édition payante.

### Administration

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| Interface web pour changer la configuration | Oui | Oui | Oui | Non, elle la montre seulement | Payant |
| Utilisateurs avec des rôles | Oui | Payant | Non | Non | Payant |
| Connexion unique à l'interface | Oui | Payant | Non | Non | Payant |
| Un espace séparé par équipe | Oui | Payant | Non | Non | Payant |
| Kubernetes | Contrôleur Ingress | Contrôleur Ingress | Contrôleur Ingress | Contrôleur Ingress | Chart Helm, opérateur payant |

### Sécurité et trafic

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| Clés d'API | Oui | Oui | Oui | Payant | Oui |
| JWT | Oui | Oui | Oui | Payant | Oui |
| OpenID Connect pour vos API | Non, prévu | Payant | Oui | Payant | Oui, déconseillé au profit de JWT |
| Quotas partagés entre les gateways | Oui | Oui | Oui | Oui | Oui |
| WAF avec les règles de l'OWASP | Oui | Non | Oui | Payant | Non |
| Cache des réponses | Oui | Oui | Oui | Payant | Oui |
| Certificats automatiques (ACME) | Non, prévu | Oui | Non | Oui | Non |
| Services TCP | Non, prévu | Oui | Oui | Oui | Oui |
| Langages des plugins | Lua | Lua, Go, JavaScript, Python | Lua, Wasm, d'autres par un programme à part | Go, Wasm | Go, JavaScript, Python, gRPC |

### IA

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| Appels aux fournisseurs de LLM | Oui | Oui | Oui | Payant | Dans un autre produit, libre |
| Limites en tokens | Oui | Payant | Oui | Non | Dans un autre produit, libre |
| API REST offerte comme serveur MCP | Oui | Payant | Oui | Non | Payant |

## Gateways IA

Ces projets partent des modèles et des agents. S'il vous faut seulement une porte vers des fournisseurs de LLM, regardez-les d'abord :
ils connaissent bien plus de fournisseurs que Soaig, qui parle le format d'[OpenAI et d'Anthropic](ai-gateway.md#llm-gateway).

| | Soaig | Higress | LiteLLM | Bifrost | agentgateway |
| --- | --- | --- | --- | --- | --- |
| Licence | Apache 2.0 | Apache 2.0 | MIT, sauf une partie payante | Apache 2.0, sauf une version payante | Apache 2.0 |
| Fait pour | Les API et l'IA | Les API et l'IA | L'IA | L'IA | Les agents d'IA, et les API |
| Interface web | Oui | Oui | Oui | Oui | Oui |
| Budgets ou quotas de tokens | Oui | Oui | Oui | Oui | Oui |
| API REST offerte comme serveur MCP | Oui | Oui | Oui | Oui, en bêta | Oui |
| Rôles des utilisateurs de l'interface | Oui | Non | Payant | Payant | Par des règles à écrire |
| Connexion unique à l'interface | Oui | Non | Jusqu'à 5 utilisateurs, puis payant | Payant | Oui |
| WAF avec les règles de l'OWASP | Oui | Oui | Non | Non | Non |

[Higress](https://higress.ai/en/), né chez Alibaba et devenu un projet de la CNCF, a la même ambition que Soaig : une seule gateway pour les API et
pour l'IA. Il est construit sur Envoy et Istio, avec des plugins en Wasm.

## Benchmark

Nous donnons le même travail à cinq gateways : 100 routes vers la même petite API, puis un quota, puis un quota et une clé d'API. Voici le
cas le plus simple :

<!-- diagram: comparison -->

Sur un CPU, avec 64 connexions :

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| Sans plugin, requêtes/s | 62 641 | 52 582 | 52 233 | 33 886 | 17 468 |
| Sans plugin, p99 | 1,5 ms | 2,6 ms | 2,2 ms | 6,1 ms | 10,7 ms |
| Quota, requêtes/s | 56 527 | 20 979 | 33 877 | 33 079 | 15 474 |
| Quota, p99 | 1,7 ms | 11,1 ms | 3,7 ms | 6,1 ms | 11,9 ms |
| Quota et clé d'API, requêtes/s | 55 123 | 18 289 | 31 345 | Payant | 7 912 |
| Quota et clé d'API, p99 | 1,8 ms | 12,1 ms | 4,1 ms | Payant | 20,8 ms |

Sur quatre CPU, avec 256 connexions :

| | Soaig | Kong | Apache APISIX | Traefik Proxy | Tyk Gateway |
| --- | --- | --- | --- | --- | --- |
| Sans plugin, requêtes/s | 137 730 | 117 213 | 116 894 | 84 868 | 52 251 |
| Sans plugin, p99 | 2,9 ms | 3,9 ms | 4,3 ms | 8,2 ms | 14,1 ms |
| Quota, requêtes/s | 128 224 | 59 510 | 88 906 | 82 974 | 47 480 |
| Quota, p99 | 3,7 ms | 14,4 ms | 6,2 ms | 8,4 ms | 15,6 ms |
| Quota et clé d'API, requêtes/s | 121 779 | 55 084 | 83 622 | Payant | 26 142 |
| Quota et clé d'API, p99 | 3,1 ms | 14,9 ms | 7,0 ms | Payant | 26,2 ms |

Le p99 est le temps sous lequel 99 % des requêtes reçoivent leur réponse, avec une gateway à pleine charge : c'est surtout de l'attente.
Traefik n'a pas de clés d'API dans sa version libre, il n'a donc pas de résultat dans le dernier cas.

### Lisez ces chiffres avec prudence

- **Nous avons écrit Soaig et ce benchmark**, et nous connaissons mieux Soaig que les autres. Ils gardent leurs réglages par défaut, sauf le
  nombre de workers, le journal d'accès et les connexions de Tyk vers l'API. Un expert de chacun ferait peut-être mieux.
- **Une gateway est rarement la limite.** Les réponses du test sont minuscules et immédiates. Avec une vraie API qui répond en 50 ms, vous ne
  verriez pas de différence entre les cinq.
- **C'est une seule sorte de requête.** HTTPS, les grosses réponses, HTTP/2, le WAF et l'IA ne sont pas comparés. Les gateways IA et Higress
  ne sont pas mesurés.
- **Les tours de Kong avec un quota varient**, de 29 % sur un CPU sans la clé et de 18 % avec elle. Les autres varient de moins de 9 %.
- Les chiffres de la page [Performance](performance.md) viennent d'autres versions et d'autres jours : ne mélangez pas les deux pages.

Médiane de 3 tours de 10 secondes le 24 décembre 2026 : les lignes montrent le tour au débit médian. Aucune erreur, et chaque gateway a
utilisé au moins 98 % de ses CPU. Mac mini avec un Apple M5 Pro, Docker Desktop 4.102.0 avec 15 CPU et 8,3 Go, Linux arm64. La gateway, l'API
et le générateur de charge ont des CPU séparés sur la même machine. Images publiées des versions ci-dessus, en HTTP, journaux d'accès
coupés, quotas comptés sur le nœud.

### Refaites-le

Docker suffit. Les [scripts](https://github.com/soaig-org/soaig-core/tree/main/bench) écrivent la configuration de chaque gateway. Si un
réglage est injuste pour l'une d'elles, [ouvrez une issue](https://github.com/soaig-org/soaig-core/issues).

```bash
git clone https://github.com/soaig-org/soaig-core
cd soaig-core
docker build -f docker/bench.Dockerfile -t soaig-bench .
export SOAIG_GATEWAY_IMAGE=ltoinel/soaig-gateway:0.6.0
bench/compare.sh 10 3
GATEWAY_CPUS=0-3 UPSTREAM_CPUS=4-7 LOAD_CPUS=8-14 CONNECTIONS=256 bench/compare.sh 10 3
```

## Laquelle choisir

- **Il vous faut une gateway en production aujourd'hui** : prenez l'une des autres. Soaig est là pour être essayé.
- **Vous routez le trafic de conteneurs ou de Kubernetes, avec des certificats automatiques** : Traefik le fait bien.
- **Vous voulez beaucoup de plugins et une grande communauté, gratuitement** : regardez Apache APISIX, ou Higress si vos besoins partent
  de l'IA.
- **Il vous faut un contrat avec une équipe de support** : Kong, Tyk et Traefik en vendent.
- **Vous voulez les API, l'IA, la sécurité et l'administration de plusieurs équipes dans un seul petit produit libre** : c'est pour
  cela que Soaig est fait. [Essayez-le](getting-started.md), et dites-nous ce qui manque.

## Sources

| Produit | Où nous avons regardé |
| --- | --- |
| Kong | [Code et plugins de la 3.9.5](https://github.com/Kong/kong/tree/3.9.5/kong/plugins), [Kong Manager OSS](https://github.com/Kong/kong-manager), pages sur les [rôles](https://developer.konghq.com/how-to/enable-rbac-with-admin-api/), [workspaces](https://developer.konghq.com/gateway/entities/workspace/), [OpenID Connect](https://developer.konghq.com/plugins/openid-connect/), [limites en tokens](https://developer.konghq.com/plugins/ai-rate-limiting-advanced/) et [MCP](https://developer.konghq.com/plugins/ai-mcp-proxy/) |
| Apache APISIX | [Code et plugins de la 3.21.0](https://github.com/apache/apisix/tree/3.21.0/apisix/plugins), [son interface](https://github.com/apache/apisix-dashboard), [comparaison avec API7](https://api7.ai/apisix-vs-api7), écrite par l'entreprise de la version payante |
| Traefik | [Fonctions de chaque produit](https://doc.traefik.io/traefik/features/), [quotas](https://doc.traefik.io/traefik/reference/routing-configuration/http/middlewares/ratelimit/) |
| Tyk | [Gateway libre](https://tyk.io/tyk-oss-gateway/), [code source](https://github.com/TykTechnologies/tyk/tree/v5.17.0), [utilisateurs de son interface](https://tyk.io/docs/tyk-dashboard/rbac/), [API vers MCP](https://tyk.io/docs/ai-management/mcps/api-to-mcp), [AI Studio](https://github.com/TykTechnologies/ai-studio) |
| Higress | [Code et plugins](https://github.com/alibaba/higress/tree/v2.2.8/plugins), [sa console](https://github.com/higress-group/higress-console) |
| LiteLLM | [Fonctions payantes](https://docs.litellm.ai/docs/enterprise), [MCP depuis OpenAPI](https://docs.litellm.ai/docs/mcp_openapi) |
| Bifrost | [Code et documentation](https://github.com/maximhq/bifrost/tree/main/docs), [version payante](https://docs.getbifrost.ai/enterprise/overview) |
| agentgateway | [Code et exemples](https://github.com/agentgateway/agentgateway/tree/v1.8.1/examples) |

Les noms et les marques appartiennent à leurs propriétaires. Aucun de ces projets n'a participé à cette page.
