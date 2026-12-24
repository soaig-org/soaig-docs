---
title: "Licences des plugins"
description: "La licence des plugins officiels de Soaig, et les règles, données et bibliothèques tierces que chacun utilise, avec leurs licences."
---

# Licences des plugins

Les plugins officiels sont sous [licence Apache 2.0](https://github.com/soaig-org/soaig-core/blob/main/LICENSE), comme le reste de
Soaig. Trois d'entre eux apportent des règles, des données ou un moteur qui viennent d'autres projets. Ces composants gardent leur
propre licence, et tous peuvent être distribués avec Soaig.

## Plugins avec des composants tiers

| Plugin | Composant | Rôle | Licence |
| --- | --- | --- | --- |
| [`waf`](security.md#waf) | [OWASP Core Rule Set](https://github.com/coreruleset/coreruleset) | Règles qui reconnaissent les attaques | Apache 2.0 |
| `waf` | [zentinel-modsec](https://crates.io/crates/zentinel-modsec) | Moteur qui exécute les règles | Apache 2.0 |
| `waf` | [libinjection](https://github.com/libinjection/libinjection), portée en Rust dans ce moteur | Trouve les injections SQL et les scripts | BSD 3-Clause |
| `waf` | `unicode.mapping` de [ModSecurity](https://github.com/owasp-modsecurity/ModSecurity) | Table de caractères | Apache 2.0 |
| [`data-mapper`](transformation.md#data-mapper) | [jaq](https://github.com/01mf02/jaq) | Exécute les filtres jq | MIT |
| [`geoip`](security.md#geoip) | [user-country](https://github.com/sapics/ip-location-db) | Pays des adresses | PDDL 1.0, domaine public |

Les moteurs de `waf` et de `data-mapper` sont écrits en Rust et utilisent de plus petites bibliothèques, toutes sous licence
permissive. [`THIRD_PARTY.md`](https://github.com/soaig-org/soaig-core/blob/main/THIRD_PARTY.md) les liste une par une.

## Tous les autres plugins

Ils n'ajoutent aucun composant d'un autre projet. Comme la gateway elle-même, ils s'appuient sur ceux-ci :

| Composant | Rôle | Licence |
| --- | --- | --- |
| [OpenResty](https://openresty.org) et ses bibliothèques Lua | Exécute la gateway et ses plugins | BSD et MIT |
| [OpenSSL](https://www.openssl.org) | Chiffrement et signatures | Apache 2.0 |
| [lua-resty-http](https://github.com/ledgetech/lua-resty-http) | Appels à d'autres services | BSD 2-Clause |

## Ce que vous ajoutez vous-même

- **Une autre base de pays**, dans `SOAIG_GEOIP_DATABASE` : celles de MaxMind, DB-IP ou IPinfo ont leurs propres conditions. Soaig
  ne les distribue pas.
- **Un service externe**, comme un fournisseur de modèles ou AbuseIPDB : ses conditions d'utilisation s'appliquent à votre compte.
- **Un plugin de la communauté** : son auteur choisit sa licence. Lisez-la avant d'installer le plugin.
