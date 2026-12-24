---
title: "DDoS : quoi protéger, et où"
description: "Protéger vos API des attaques DDoS : ce que votre hébergeur doit arrêter avant la gateway, et ce que Soaig limite, bannit et refuse lui-même."
---

# Protéger vos API des attaques DDoS

Une attaque DDoS utilise de nombreuses machines pour rendre vos API indisponibles. Il en existe deux sortes, qui ne s'arrêtent pas
au même endroit.

| L'attaque | Ce qu'elle épuise | Qui l'arrête |
| --- | --- | --- |
| Trop de données | Votre connexion à internet | Votre hébergeur, ou un service placé devant vos gateways |
| Trop de requêtes | Vos gateways et vos API | Soaig, avec les plugins ci-dessous |

## Avant la gateway

Quand la connexion est pleine, vos clients n'atteignent plus la gateway, quoi qu'elle fasse. Il faut arrêter cela plus tôt, chez
quelqu'un dont le réseau est bien plus grand. Regardez d'abord ce que votre hébergeur inclut déjà, comme
[OVHcloud](https://www.ovhcloud.com/en/security/anti-ddos/) ou [AWS](https://aws.amazon.com/shield/features/). Vous pouvez aussi
placer devant un service comme [Cloudflare](https://developers.cloudflare.com/ddos-protection/).

Avec un service placé devant, deux réglages comptent :

1. **Fermez l'autre entrée.** Dans le pare-feu de votre hébergeur, n'acceptez que ses adresses sur les ports de la gateway.
   Cloudflare [publie les siennes](https://developers.cloudflare.com/fundamentals/concepts/cloudflare-ip-addresses/). Sinon, celui qui trouve l'adresse de votre gateway contourne
   la protection.
2. **Prévenez la gateway.** Mettez les mêmes adresses dans
   [`SOAIG_TRUSTED_PROXIES`](operations.md#derriere-un-repartiteur-de-charge). Sinon tous les clients ont l'adresse de ce service,
   et les limites ci-dessous refusent tout le monde d'un coup.

## Dans la gateway

Ces trois plugins travaillent ensemble, sur tout un workspace :

```yaml
plugins:
  - name: connections
    plugin: connection-limiting
    config:
      connections: 100
  - name: speed
    plugin: rate-limiting
    config:
      by: ip
      limits: [{ window: minute, limit: 600 }]
  - name: ban
    plugin: ban
    config:
      refusals: 1000
      period: 600
      duration: 3600
```

- [`connection-limiting`](plugins/traffic.md#connection-limiting) arrête une adresse qui garde beaucoup de requêtes ouvertes à la
  fois.
- [`rate-limiting`](plugins/traffic.md#rate-limiting) arrête une adresse qui en envoie trop.
- [`ban`](plugins/security.md#ban) ferme la porte pendant une heure à une adresse qui continue après 1000 refus en 10 minutes.

Ces nombres sont un point de départ, pas une règle. Beaucoup de personnes peuvent partager une adresse, comme celles d'une
entreprise ou d'un réseau mobile : regardez votre trafic habituel, et laissez de la marge au-dessus.

D'autres aident aussi :

- [`geoip`](plugins/security.md#geoip) refuse les pays où vous n'avez aucun client.
- [`response-cache`](plugins/traffic.md#response-cache) répond à la place de votre API.
- [`waf`](plugins/security.md#waf) trouve les attaques dans les requêtes. Il coûte bien plus qu'une limite : ce n'est pas une
  réponse à un flot de requêtes.

Certaines protections sont toujours actives : la gateway ferme une connexion qui met plus de 10 secondes à envoyer ses en-têtes, et
refuse un corps au-dessus de la [limite du service](operations.md#taille-maximale-des-requetes).

## Pendant une attaque

Une attaque qui vient de milliers d'adresses, chacune sous ses limites, passe les limites ci-dessus. Activez le mode
[**sous attaque**](plugins/security.md#under-attack), depuis la page **Sécurité** du [portail](portal.md). Les clients avec une clé
passent comme d'habitude. Les autres ont des limites bien plus basses, une par adresse et une pour toutes les adresses réunies, ou
sont tous refusés si vous le choisissez. Le mode s'arrête tout seul après une heure, sauf si vous choisissez une autre durée.

## À quoi s'attendre

- Pendant une attaque, des clients honnêtes sans clé peuvent être refusés aussi : rien ne les distingue des autres.
- Refuser une requête coûte encore un peu. S'il y en a assez, les gateways ne font plus que refuser : la page **Flotte** du
  [portail](portal.md) montre leur charge.
