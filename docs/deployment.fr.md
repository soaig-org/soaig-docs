---
title: "Control plane centralisé ou dans le cluster"
description: "Deux façons de déployer Soaig : un control plane pour l'entreprise, ou un dans le cluster Kubernetes de chaque projet. Comment choisir et installer."
---

# Où placer le control plane

Les gateways tournent toujours près de vos API. Le control plane peut être partagé par l'entreprise, ou vivre avec un
projet. Dans les deux cas, votre trafic ne passe jamais par lui.

!!! warning "Pas prêt pour la production avant la version 1.0"
    Les versions avant la 1.0 servent à essayer Soaig. Voir la [feuille de route](roadmap.md).

## Choisir

| | Control plane centralisé | Dans le cluster du projet |
| --- | --- | --- |
| Qui l'exploite | Une équipe plateforme | L'équipe du projet |
| Gateways | À plusieurs endroits, clusters ou serveurs | Dans le même cluster |
| Configuration | La même sur toutes les gateways, ou par cluster de gateways | La sienne |
| À maintenir | Un control plane et un PostgreSQL | Un de chaque par projet |
| Identité d'une gateway | Un jeton que vous lui donnez une fois | Le compte de son pod, donné par Kubernetes |
| S'installe avec | Docker ou Helm | Helm |

!!! warning "Séparez les projets avec des clusters"
    Une gateway qui ne nomme aucun cluster reçoit toute la configuration de son control plane, tous workspaces compris.
    Si la gateway d'un projet ne doit pas servir les routes d'un autre, placez-la dans un cluster : elle ne reçoit alors
    que les workspaces qu'un administrateur a donnés à ce cluster. Voir [Séparer les projets](#separer-les-projets).

## Control plane centralisé

<!-- diagram: central -->

C'est la gateway qui ouvre la connexion, vers le port 8005 du control plane. Le réseau d'un projet doit seulement la
laisser sortir : aucun port à ouvrir vers la gateway.

### 1. Lancer le control plane

Il lui faut une base PostgreSQL déjà en place :

```bash
export SOAIG_DATABASE_URL='postgres://soaig:password@db.example.com:5432/soaig?sslmode=require'
export SOAIG_ADMIN_TOKEN=$(openssl rand -hex 32) # keep it
docker run -d --name soaig-control-plane --restart unless-stopped \
  --read-only --cap-drop ALL --security-opt no-new-privileges \
  -p 8005:8005 -p 127.0.0.1:8001:8001 \
  -e SOAIG_DATABASE_URL -e SOAIG_ADMIN_TOKEN \
  -v soaig-keys:/etc/soaig/tls \
  ghcr.io/soaig-org/soaig-control-plane:0.12.0
```

À son premier démarrage, il crée les clés de l'installation dans le volume `soaig-keys`. Sauvegardez ce volume avec la base, toujours
ensemble : un control plane qui a perdu ses clés refuse de démarrer, car de nouvelles clés couperaient toutes les gateways.

!!! warning "Gardez l'Admin API privée"
    Elle parle en HTTP simple sur le port 8001. La commande ci-dessus ne l'ouvre qu'à la machine elle-même. Pour y
    accéder d'ailleurs, placez-la derrière un proxy TLS, sur un réseau privé. Gardez aussi le port 8005 sur votre réseau privé : un
    client sans certificat peut seulement y demander à rejoindre Soaig, avec un jeton.

### 2. Lancer une gateway

Sur la machine du control plane, [`soaigctl`](https://github.com/soaig-org/soaig-core/releases) donne un jeton à la gateway
`orders-1`. Il sert une fois, pendant une heure :

```bash
export SOAIG_ADMIN_URL=http://localhost:8001 SOAIG_ADMIN_TOKEN=...
soaigctl join-token orders-1
```

Sur la machine de la gateway, donnez ce jeton et l'adresse du control plane :

```bash
docker run -d --name soaig-gateway --restart unless-stopped -p 8000:8000 \
  --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
  -e SOAIG_CONTROL_PLANE=soaig.example.com:8005 \
  -e SOAIG_JOIN_TOKEN=soaig_join_... \
  -v soaig-state:/var/lib/soaig \
  ghcr.io/soaig-org/soaig-gateway:0.12.0
```

La gateway obtient son certificat et le renouvelle seule. Le volume le garde avec la dernière configuration : la gateway peut redémarrer
même si le control plane est arrêté. Il lui faut un nouveau jeton si elle perd ce volume, ou si elle reste arrêtée jusqu'à la fin de son
certificat.

### 3. Vérifier

Sur la machine du control plane :

```bash
curl -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" http://localhost:8001/v1/data-planes
```

La réponse liste `orders-1` et son état, `healthy` quand elle a la dernière configuration. Changez ensuite la configuration avec l'[Admin API](admin-api.md).

### Séparer les projets

Un cluster est un groupe de gateways qui servent les mêmes workspaces. Créez le [workspace](admin-api.md) `payments`, puis déclarez un
cluster et créez son jeton :

```bash
curl -X PUT http://localhost:8001/v1/clusters/payments \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"workspaces": ["payments"]}'
soaigctl join-token --cluster payments --days 90 payments-2026
```

Toutes les gateways du cluster démarrent avec ce même jeton, avec la commande de l'étape 2. Ici, il sert pendant 90 jours. Pour le
révoquer avant, appelez `DELETE /v1/join-tokens/payments-2026` : les gateways déjà inscrites restent.

Une gateway reçoit le contenu des workspaces de son cluster et rien d'autre. Le jeton donne le cluster : un projet ne peut donc pas
rejoindre celui d'un autre.

### Refuser une gateway volée

Donnez son nom, tel que la liste de l'étape 3 le montre :

```bash
soaigctl remove-gateway orders-1
```

La gateway est coupée en moins de 20 secondes, et ne reçoit plus rien. Pour la remplacer sous le même nom, donnez un nouveau jeton à la
nouvelle.

!!! warning "Elle garde ce qu'elle a déjà"
    Une gateway volée a toujours sa dernière configuration, et peut la servir. Changez les clés des consumers qu'elle servait, et
    les secrets qu'elle avait dans des fichiers.

Dans Kubernetes, une gateway qui prouve son cluster avec un compte de service n'a pas de certificat : supprimez son pod, ou retirez le
compte du cluster.

### Changer la clé de signature

Le control plane signe chaque configuration avec la clé de `signing.key`, et une gateway refuse ce qu'aucune clé connue d'elle n'a signé.
Depuis la version 0.10.0, vous pouvez changer cette clé pendant que les gateways servent.

!!! warning "Mettez d'abord toutes les gateways en 0.13.0"
    Une gateway plus ancienne n'apprend pas la nouvelle clé. Elle refuse alors toute nouvelle configuration, et garde celle qu'elle a.

1. Sauvegardez le volume `soaig-keys`. Ajoutez ensuite une nouvelle clé, et redémarrez le control plane :

    ```bash
    docker run --rm -v soaig-keys:/keys --entrypoint soaigctl \
      ghcr.io/soaig-org/soaig-gateway:0.12.0 rotate-signing-key /keys/signing.key
    docker restart soaig-control-plane
    ```

2. Attendez que le [portail](portal.md#suivre-le-trafic) montre toutes les gateways en ligne, sans erreur. Elles ont appris la nouvelle clé
   toutes seules.

3. Retirez la clé précédente, et redémarrez encore le control plane :

    ```bash
    docker run --rm -v soaig-keys:/keys --entrypoint soaigctl \
      ghcr.io/soaig-org/soaig-gateway:0.12.0 rotate-signing-key --finish /keys/signing.key
    docker restart soaig-control-plane
    ```

Une gateway absente à l'étape 2 apprend la clé à son retour, tant que la précédente est encore là. Après l'étape 3, arrêtez-la
une minute, puis relancez-la avec un volume vide et un nouveau jeton.

Avec plusieurs control planes, avec vos propres fichiers ou dans Kubernetes, il y a un fichier à copier : suivez [les
étapes](https://github.com/soaig-org/soaig-core/blob/v0.12.0/docs/protocol.md#files), en anglais.

### Avec des fichiers plutôt que des jetons

Vous pouvez aussi émettre les certificats vous-même, sur une autre machine, et les copier :

```bash
soaigctl certs --dir certs --host soaig.example.com
soaigctl certs --dir certs --data-plane orders-1
soaigctl certs --dir certs --cluster payments
```

| Dossier | Va sur |
| --- | --- |
| `certs/control-plane` | Le control plane, dans `/etc/soaig/tls` |
| `certs/orders-1` | La gateway `orders-1`, et aucune autre, dans `/etc/soaig/tls` |
| `certs/payments` | Toutes les gateways du cluster `payments`, avec `SOAIG_CLUSTER=payments` |
| `certs/authority` | Nulle part. Gardez-le en lieu sûr : sa clé peut émettre de nouveaux certificats |

- Ils durent un an, ou le nombre de jours donné par `--days`, et se renouvellent comme les autres. Le dossier du control plane a besoin
  de `ca.key` pour cela : qui le lit peut créer des gateways.
- Les conteneurs tournent avec l'utilisateur 65532, qui doit pouvoir lire ces fichiers : `sudo chown -R 65532:65532 orders-1`.
- Si votre installation est plus ancienne que la version 0.8.0, relancez la première commande, copiez le dossier du control plane et
  redémarrez-le : il renouvelle ensuite les certificats.
- Pour refuser un certificat que plusieurs gateways partagent, lancez `soaigctl certs --dir certs --revoke payments`, puis copiez
  `certs/control-plane/crl.pem` dans le dossier du control plane. Aucun redémarrage n'est nécessaire.
- Avec votre propre autorité, mettez sa liste de certificats révoqués (CRL, en PEM) dans ce fichier.
- Avec le chart Helm, le fichier va dans son secret : suivez [Refuse a
  project](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#refuse-a-project), en anglais.

### Avec Helm

Le même chart peut installer le control plane centralisé dans un cluster, et les gateways de chaque projet dans le leur.
Suivez [Control plane of the company](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#control-plane-of-the-company),
en anglais, qui donne toutes les commandes.

Chaque projet a son [cluster](#separer-les-projets). La façon dont ses gateways prouvent qu'elles en font partie dépend de l'endroit où
elles tournent :

| Le projet est | Ses gateways prouvent leur cluster avec |
| --- | --- |
| [Dans un autre Kubernetes](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#a-project-in-another-kubernetes) | Un jeton, donné par le bouton **Ajouter une gateway** du portail ou par `soaigctl join-token --cluster`. Un nouveau pod en a aussi besoin : remplacez-le avant sa fin, un an au plus. Elles peuvent aussi partager [un certificat](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#with-a-certificate-instead-of-a-token) |
| [Dans le même Kubernetes](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#a-project-in-the-same-kubernetes), dans son propre namespace | Leur compte Kubernetes, avec le nom du cluster dans `gateway.cluster`. Rien à émettre |

## Dans le cluster Kubernetes du projet

Le [chart Helm](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig) installe les deux. Il demande Kubernetes
1.30 ou plus, et une base PostgreSQL qui existe déjà, sauf pour un essai.

<!-- diagram: cluster -->

- **Tout est au même endroit** : le control plane, ses gateways et vos API. Le projet ne dépend d'aucune autre équipe.
- **Aucun certificat à émettre à la main** : Kubernetes se porte garant de chaque pod. Une gateway ajoutée par
  l'autoscaling rejoint les autres toute seule.
- **PostgreSQL reste le vôtre** : le chart utilise une base existante, dans le cluster ou en dehors.
- **L'Admin API reste à l'intérieur** : c'est un service privé du cluster.

### L'essayer

Une commande installe Soaig avec un PostgreSQL qui a un disque, mais ni sauvegarde ni réplique :

```bash
helm install soaig oci://ghcr.io/soaig-org/charts/soaig --namespace soaig --create-namespace \
  --set controlPlane.database.trial=true
```

Helm affiche ensuite comment ouvrir le portail, et la commande qui donne le lien du premier administrateur. Pour supprimer l'essai avec ses données :

```bash
helm uninstall soaig --namespace soaig
kubectl delete namespace soaig
```

### Installer le chart

Pour une vraie installation, utilisez votre propre base. Le chart 0.10.0 installe la [version 0.12.0](changelog.md) de Soaig. Remplacez l'adresse par celle de votre base :

```bash
kubectl create namespace soaig
kubectl --namespace soaig create secret generic soaig-database \
  --from-literal=uri='postgres://user:password@host:5432/soaig'

helm install soaig oci://ghcr.io/soaig-org/charts/soaig --namespace soaig \
  --set controlPlane.database.existingSecret=soaig-database
```

Helm affiche les mêmes commandes. Le chart a d'autres
[exemples](https://github.com/soaig-org/soaig-charts/tree/main/examples) : HTTPS, quotas partagés et autoscaling.

Pour passer à une nouvelle version, sauvegardez la base, puis suivez la [mise à jour du chart](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#update), en anglais.
Mettez à jour toutes les gateways, y compris celles hors du cluster, avant d'[utiliser les nouveautés](operations.md#mettre-a-jour)
ou d'installer un plugin qui [demande une version plus récente](marketplace.md#installer-un-plugin).

!!! warning "Gardez l'autorité des certificats"
    `helm uninstall` laisse le secret `soaig-authority`. Sauvegardez-le avec la base : une nouvelle installation sur la
    même base en a besoin.

    Sauvegardez-le de nouveau après une mise à jour depuis un chart antérieur au 0.6.0 : il reçoit `encryption.key`, qui
    protège les clés privées des workspaces dans la base.

### Passer au chart 0.10.0

[23 plugins](marketplace.md#installer-les-plugins-manquants), comme `waf` et `oidc`, ne sont plus dans l'image de la
gateway. **Avant** `helm upgrade`, cette commande installe ceux que vous utilisez. Elle demande le chart 0.9.0 :

```bash
kubectl --namespace soaig run soaig-plugins --rm --attach --restart Never \
  --image ghcr.io/soaig-org/soaig-gateway:0.12.0 --overrides '{"spec": {"containers": [{
    "name": "soaig-plugins", "image": "ghcr.io/soaig-org/soaig-gateway:0.12.0",
    "command": ["soaigctl", "plugin", "missing", "--install"],
    "env": [{"name": "SOAIG_ADMIN_URL", "value": "http://soaig-admin:8001"},
      {"name": "SOAIG_ADMIN_TOKEN", "valueFrom": {"secretKeyRef": {"name": "soaig-admin", "key": "token"}}}]}]}}'
```

Si vous l'avez oubliée, ne supprimez pas les anciennes gateways : elles continuent de servir. Lancez la commande, et la mise à jour se
termine toute seule.

Le chart est maintenant sur `ghcr.io`. Docker Hub garde les versions jusqu'à la 0.9.0, et n'en reçoit plus.

### Se connecter avec les comptes de l'entreprise

Mettez dans un secret ce que votre fournisseur OpenID Connect vous a donné, puis ajoutez ces valeurs. La suite est dans
[Authentification unique](admin-api.md#authentification-unique) :

```bash
kubectl --namespace soaig create secret generic soaig-oidc \
  --from-literal=client-id=soaig --from-file=client-secret=client-secret.txt
```

```yaml
controlPlane:
  oidc:
    existingSecret: soaig-oidc
  settings:
    SOAIG_OIDC_ISSUER: https://login.example.com
    SOAIG_PUBLIC_URL: https://soaig.example.com
```

### Donner à la gateway les clés des autres services

Les plugins [`llm-proxy`](plugins/ai.md#llm-proxy) et [`upstream-auth`](plugins/access.md#upstream-auth) les lisent dans un secret Kubernetes par workspace. Ici, la clé `openai` du secret
`llm-keys` donne `secret: openai` aux plugins du workspace `default` :

```yaml
gateway:
  secrets:
    default: llm-keys
```

### Sans control plane

Sans PostgreSQL ni control plane, une gateway peut aussi tourner seule sur un fichier : voir
[Démarrage rapide](getting-started.md).
