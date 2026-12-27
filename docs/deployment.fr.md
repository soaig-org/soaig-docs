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
| Identité d'une gateway | Un certificat que vous émettez | Le compte de son pod, donné par Kubernetes |
| S'installe avec | Docker ou Helm | Helm |

!!! warning "Séparez les projets avec des clusters"
    Une gateway qui ne nomme aucun cluster reçoit toute la configuration de son control plane, tous workspaces compris.
    Si la gateway d'un projet ne doit pas servir les routes d'un autre, placez-la dans un cluster : elle ne reçoit alors
    que les workspaces qu'un administrateur a donnés à ce cluster. Voir [Séparer les projets](#separer-les-projets).

## Control plane centralisé

<!-- diagram: central -->

C'est la gateway qui ouvre la connexion, vers le port 8005 du control plane. Le réseau d'un projet doit seulement la
laisser sortir : aucun port à ouvrir vers la gateway.

### 1. Créer les certificats

Avec [`soaigctl`](https://github.com/soaig-org/soaig-core/releases), sur la machine de l'administrateur. `--host` est
le nom que les gateways appelleront, `--data-plane` le nom d'une gateway :

```bash
soaigctl certs --dir certs --host soaig.example.com
soaigctl certs --dir certs --data-plane orders-1
```

| Dossier | Destination |
| --- | --- |
| `certs/control-plane` | Le control plane |
| `certs/orders-1` | La gateway `orders-1`, et aucune autre |
| `certs/authority` | Nulle part. Gardez-le en lieu sûr : sa clé permet d'émettre de nouveaux certificats |

Les certificats sont valables un an. Choisissez un autre nombre de jours avec `--days`, de 1 à 3650.

Ils se renouvellent tout seuls à la moitié de leur vie, sans redémarrage, et l'autorité reçoit dix ans de plus avant sa
fin. Chaque gateway garde son nouveau certificat dans son volume. Trois choses à savoir :

- Le dossier du control plane contient `ca.key`, la clé de l'autorité : qui la lit peut créer des gateways. Sans ce
  fichier, rien ne se renouvelle. Relancez les mêmes commandes avant la fin, puis copiez les nouveaux `tls.crt` et `tls.key`.
- Si votre installation est antérieure à la version 0.8.0, relancez la commande du control plane avec les mêmes options,
  copiez son dossier et redémarrez-le.
- Une gateway restée éteinte jusqu'à la fin de son certificat en attend un nouveau de votre part.

### 2. Lancer le control plane

Il lui faut une base PostgreSQL déjà en place. Les conteneurs tournent avec l'utilisateur 65532, qui doit pouvoir lire
les clés :

```bash
export SOAIG_DATABASE_URL='postgres://soaig:password@db.example.com:5432/soaig?sslmode=require'
export SOAIG_ADMIN_TOKEN=$(openssl rand -hex 32) # keep it
sudo chown -R 65532:65532 certs/control-plane
docker run -d --name soaig-control-plane --restart unless-stopped \
  -p 8005:8005 -p 127.0.0.1:8001:8001 \
  -e SOAIG_DATABASE_URL -e SOAIG_ADMIN_TOKEN \
  -v "$PWD/certs/control-plane:/etc/soaig/tls:ro" \
  ltoinel/soaig-control-plane:0.8.0
```

!!! warning "Gardez l'Admin API privée"
    Elle parle en HTTP simple sur le port 8001. La commande ci-dessus ne l'ouvre qu'à la machine elle-même. Pour y
    accéder d'ailleurs, placez-la derrière un proxy TLS, sur un réseau privé.

### 3. Lancer une gateway

Copiez le dossier `orders-1` sur la machine de la gateway, puis donnez-lui l'adresse du control plane avec
`SOAIG_CONTROL_PLANE` :

```bash
sudo chown -R 65532:65532 orders-1
docker run -d --name soaig-gateway --restart unless-stopped -p 8000:8000 \
  -e SOAIG_CONTROL_PLANE=soaig.example.com:8005 \
  -v "$PWD/orders-1:/etc/soaig/tls:ro" -v soaig-state:/var/lib/soaig \
  ltoinel/soaig-gateway:0.8.0
```

Le volume garde la dernière configuration : la gateway peut redémarrer même si le control plane est arrêté.

### 4. Vérifier

Sur la machine du control plane :

```bash
curl -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" http://localhost:8001/v1/data-planes
```

La réponse liste `orders-1` et son état, `healthy` quand elle a la dernière configuration. Changez ensuite la configuration avec l'[Admin API](admin-api.md).

### Séparer les projets

Un cluster est un groupe de gateways qui servent les mêmes workspaces. Sur la machine de l'administrateur, créez le
[workspace](admin-api.md) `payments`, puis déclarez un cluster et émettez son certificat :

```bash
curl -X PUT http://localhost:8001/v1/clusters/payments \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"workspaces": ["payments"]}'
soaigctl certs --dir certs --cluster payments
```

Toutes les gateways du cluster partagent `certs/payments`. Sur chaque serveur du projet, donnez le nom du cluster à la
gateway :

```bash
sudo chown -R 65532:65532 payments
docker run -d --name soaig-gateway --restart unless-stopped -p 8000:8000 \
  -e SOAIG_CONTROL_PLANE=soaig.example.com:8005 -e SOAIG_CLUSTER=payments \
  -v "$PWD/payments:/etc/soaig/tls:ro" -v soaig-state:/var/lib/soaig \
  ltoinel/soaig-gateway:0.8.0
```

La gateway reçoit le contenu de ses workspaces et rien d'autre. Le certificat prouve le nom : un projet ne peut donc pas
rejoindre le cluster d'un autre. Un cluster que personne n'a déclaré apparaît dans le portail quand il se connecte, et
reçoit une configuration vide.

### Refuser une gateway volée

Depuis la version 0.5.0, vous pouvez révoquer le certificat d'une gateway. Sur la machine de l'administrateur, donnez son nom, ou
celui de son cluster, à côté de l'autorité du control plane :

```bash
soaigctl certs --dir certs --revoke orders-1
```

Copiez `certs/control-plane/crl.pem` dans le dossier `SOAIG_TLS_DIR` de chaque instance du control plane. Aucun redémarrage n'est
nécessaire : la gateway est coupée en moins de 20 secondes, et ne reçoit plus rien.

!!! warning "Elle garde ce qu'elle a déjà"
    Une gateway volée a toujours sa dernière configuration, et peut la servir. Changez les clés des consumers qu'elle servait, et
    les secrets qu'elle avait dans des fichiers.

- Les gateways d'un cluster partagent leur certificat : elles sont révoquées ensemble.
- Pour remplacer la gateway sous le même nom, émettez un nouveau certificat : `soaigctl certs --dir certs --data-plane orders-1`.
- Avec votre propre autorité, mettez sa liste de certificats révoqués (CRL, en PEM) dans ce fichier.
- Avec le chart Helm, le fichier va dans son secret : suivez [Refuse a
  project](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#refuse-a-project), en anglais.
- Dans Kubernetes, une gateway qui prouve son cluster avec un compte de service n'a pas de certificat : supprimez son pod, ou
  retirez le compte du cluster.

### Avec Helm

Le même chart peut installer le control plane centralisé dans un cluster, et les gateways de chaque projet dans le leur.
Suivez [Control plane of the company](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#control-plane-of-the-company),
en anglais, qui donne les commandes pour les certificats.

Chaque projet donne le nom de son [cluster](#separer-les-projets) dans `gateway.cluster`. La façon dont ses pods prouvent ce
nom dépend de l'endroit où ils tournent :

| Le projet est | Ses gateways prouvent leur cluster avec |
| --- | --- |
| [Dans un autre Kubernetes](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#a-project-in-another-kubernetes) | Un certificat que vous émettez. Il dure un an, sauf si vous choisissez une autre durée. Les pods le renouvellent, mais l'oublient quand ils sont remplacés : émettez-le de nouveau avant sa fin |
| [Dans le même Kubernetes](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#a-project-in-the-same-kubernetes), dans son propre namespace | Leur compte Kubernetes, sans certificat à émettre |

## Dans le cluster Kubernetes du projet

Le [chart Helm](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig) installe les deux. Il demande Kubernetes
1.30 ou plus, et une base PostgreSQL qui existe déjà.

<!-- diagram: cluster -->

- **Tout est au même endroit** : le control plane, ses gateways et vos API. Le projet ne dépend d'aucune autre équipe.
- **Aucun certificat à émettre à la main** : Kubernetes se porte garant de chaque pod. Une gateway ajoutée par
  l'autoscaling rejoint les autres toute seule.
- **PostgreSQL reste le vôtre** : le chart utilise une base existante, dans le cluster ou en dehors.
- **L'Admin API reste à l'intérieur** : c'est un service privé du cluster.

### Installer le chart

Le chart 0.6.0 installe la [version 0.8.0](changelog.md) de Soaig. Remplacez l'adresse par celle de votre base :

```bash
kubectl create namespace soaig
kubectl --namespace soaig create secret generic soaig-database \
  --from-literal=uri='postgres://user:password@host:5432/soaig'

helm install soaig oci://registry-1.docker.io/ltoinel/soaig --namespace soaig \
  --set controlPlane.database.existingSecret=soaig-database
```

Helm affiche ensuite comment joindre le portail et l'Admin API. Le chart a d'autres
[exemples](https://github.com/soaig-org/soaig-charts/tree/main/examples) : HTTPS, quotas partagés et autoscaling, ou une base
pour un essai.

Pour passer à une nouvelle version, sauvegardez la base, puis suivez la [mise à jour du chart](https://github.com/soaig-org/soaig-charts/tree/main/charts/soaig#update), en anglais.
Mettez à jour toutes les gateways, y compris celles hors du cluster, avant d'installer `waf`, `data-mapper` ou `pricing` depuis la
[marketplace](marketplace.md#installer-un-plugin) : leurs versions demandent Soaig 0.7.0.

!!! warning "Gardez l'autorité des certificats"
    `helm uninstall` laisse le secret `soaig-authority`. Sauvegardez-le avec la base : une nouvelle installation sur la
    même base en a besoin.

    Sauvegardez-le de nouveau après une mise à jour depuis un chart antérieur au 0.6.0 : il reçoit `encryption.key`, qui
    protège les clés privées des workspaces dans la base.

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
