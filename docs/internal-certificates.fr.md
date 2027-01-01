---
title: "Certificats internes, renouvelés avec ACME"
description: "Chiffrer le trafic entre les gateways et vos API : Soaig signe les certificats de vos serveurs, qui les renouvellent seuls avec ACME."
---

# Des certificats internes, renouvelés par vos serveurs

Les gateways peuvent appeler vos API en HTTPS sans certificat public, et sans autorité à gérer vous-même. À partir de la version 0.13.0,
le control plane signe les certificats de vos serveurs. nginx, Caddy ou Certbot demande le premier, puis les suivants, avec
[ACME](https://www.rfc-editor.org/rfc/rfc8555), le protocole de Let's Encrypt. Plus personne ne copie de fichier.

<!-- diagram: internal-certificates -->

- **Rien à ouvrir.** Le control plane n'appelle jamais votre serveur, et n'a besoin d'aucun enregistrement DNS : un secret remplace le défi
  ACME.
- **La clé privée reste sur le serveur.** Seule la demande de certificat en sort.
- **Chaque serveur n'obtient que son propre nom.** Son secret donne des certificats pour l'hôte d'un seul service, et rien d'autre.
- **Chaque workspace a sa propre autorité.** Une équipe ne peut pas se faire passer pour les services d'une autre.

## L'activer

### 1. Ouvrir le control plane en HTTPS

ACME ne marche qu'en HTTPS. Mettez [`SOAIG_ADMIN_TLS_LISTEN`](settings.md) à `:8443` sur le control plane, ou placez-le derrière un proxy
HTTPS qui garde l'hôte. Vos serveurs doivent joindre cette adresse, y compris à travers
[`SOAIG_ADMIN_ALLOWED_IPS`](settings.md) si vous l'utilisez.

Avec `SOAIG_ADMIN_TLS_LISTEN`, copiez `ca.crt`, qui se trouve avec les clés du control plane, sur chaque serveur, pour qu'il fasse confiance
à cette adresse. Ce fichier n'est pas secret. Appelez le control plane par un nom de son certificat : `soaig-control-plane` quand il a créé
ses clés lui-même.

### 2. Donner l'accès à un service

Dans le portail, ouvrez l'onglet **Certificats** du workspace. Un administrateur crée l'autorité des serveurs, puis un éditeur choisit
**Renouveler automatiquement** et le service. Le portail montre la configuration à copier, pour nginx, Caddy et Certbot.

Avec l'Admin API, en HTTPS ou sur localhost :

```bash
workspace=http://localhost:8001/v1/workspaces/default
curl -X POST $workspace/server-authority -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d '{}'
curl -X POST $workspace/server-renewals -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"service": "orders"}'
```

La réponse contient le chemin de l'annuaire (`directory`), l'identifiant `key_id` et le `secret`. Le secret n'est plus affiché ensuite.

### 3. Régler le serveur

???+ example "nginx"

    ```nginx
    # In the block http, with the module ngx_http_acme_module
    resolver 10.0.0.2;
    acme_issuer soaig {
        uri https://soaig-control-plane:8443/acme/default/orders/directory;
        external_account_key KEY_ID /etc/soaig/orders.secret;
        ssl_trusted_certificate /etc/soaig/ca.crt;
        state_path /var/cache/nginx/acme-soaig;
        accept_terms_of_service;
    }
    acme_shared_zone zone=ngx_acme_shared:1M;

    server {
        listen 443 ssl;
        server_name orders.internal;
        acme_certificate soaig;
        ssl_certificate       $acme_certificate;
        ssl_certificate_key   $acme_certificate_key;
        ssl_certificate_cache max=2;
    }
    ```

    Le fichier `orders.secret` contient le secret, seul. `resolver` est votre serveur DNS. Le module
    [ngx_http_acme_module](https://nginx.org/en/docs/http/ngx_http_acme_module.html) est fourni avec l'image officielle de nginx.

??? example "Caddy"

    ```text
    orders.internal {
        tls {
            issuer acme {
                dir https://soaig-control-plane:8443/acme/default/orders/directory
                trusted_roots /etc/soaig/ca.crt
                eab KEY_ID SECRET
            }
        }
        reverse_proxy localhost:8080
    }
    ```

??? example "Certbot"

    ```bash
    export REQUESTS_CA_BUNDLE=/etc/soaig/ca.crt
    certbot certonly --standalone --non-interactive --agree-tos \
      --register-unsafely-without-email \
      --server https://soaig-control-plane:8443/acme/default/orders/directory \
      --eab-kid KEY_ID --eab-hmac-key SECRET \
      --domain orders.internal
    ```

    `certbot renew`, avec le même `REQUESTS_CA_BUNDLE`, le renouvelle ensuite. Certbot écrit des fichiers : réglez votre serveur pour
    qu'il les lise.

Nous avons essayé ces trois-là. Un autre client convient s'il connaît l'external account binding (EAB).

### 4. Accepter ces certificats

Une fois que le serveur répond en HTTPS, changez le service :

```yaml
services:
  - name: orders
    protocol: https
    host: orders.internal
    workspace_authority: true
```

Les gateways vérifient maintenant le certificat à chaque nouvelle connexion, et refusent les autorités publiques pour ce service. Les
[contrôles de santé](operations.md#controles-de-sante) en HTTPS acceptent les mêmes certificats, quand tous les services de l'upstream
nomment leurs propres autorités. Si ces services ont des hôtes différents, réglez le `host` du contrôle de santé.

## Au quotidien

| Vous voulez | Faites ceci |
| --- | --- |
| Savoir qui renouvelle | L'onglet **Certificats** montre la dernière utilisation de chaque accès |
| Être prévenu | Un [problème](monitoring.md) s'ouvre 14 jours avant l'expiration du dernier certificat d'un service |
| Arrêter un serveur | Arrêtez son renouvellement, puis révoquez son certificat. Les gateways le refusent en quelques secondes |
| Changer l'hôte d'un service | Son serveur doit redemander un certificat : l'ancien porte l'ancien nom. Le même secret ouvre alors le nouveau nom : arrêtez d'abord le renouvellement si le nouvel hôte est un autre serveur |
| Remplacer l'autorité | Les gateways acceptent les deux jusqu'à ce que vous refusiez l'ancienne. Les serveurs qui renouvellent changent seuls en moins de deux mois |

Un certificat vit 90 jours, et les clients le renouvellent en général un mois avant la fin. Quand le control plane est arrêté, les
renouvellements attendent et le trafic continue.

## Sans ACME

Un serveur sans client ACME peut recevoir un certificat à la main, pour un an au plus :

```bash
curl -X POST $workspace/server-certificates -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"service": "orders", "days": 365}' | jq -r '.certificate + .private_key' > orders.pem
```

Soaig montre la clé privée une seule fois et ne la garde pas. Pour la garder sur le serveur, envoyez une demande de certificat (CSR) dans le
champ `request`.

!!! note "Ce qu'il ne fait pas"
    - Mettez toutes les gateways à jour en 0.13.0 avant de l'utiliser : une plus ancienne refuse toute la configuration dès qu'un
      certificat de service est révoqué, et garde celle qu'elle a.
    - Il ne marche pas avec `grpcs`, ni sur une gateway sans control plane.
    - Le certificat est pour le `host` du service. Avec un [upstream](operations.md#controles-de-sante), chaque cible présente un
      certificat pour ce même nom : le même accès marche sur plusieurs serveurs.
    - Un service peut commencer 50 commandes par jour.
    - Une autorité que vous avez refusée ou supprimée ne revient jamais, même dans les `authorities` d'un service : sa liste de certificats
      révoqués n'existe plus.
    - Il signe vos serveurs. Pour les clients de la gateway, voyez le [TLS mutuel](operations.md#tls-mutuel-mtls).
