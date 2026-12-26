---
title: "Contrôleur Ingress pour Kubernetes"
description: "Servez les objets Ingress de Kubernetes avec Soaig : routes, certificats de cert-manager, clés d'API ou limites ajoutées avec ses plugins."
---

# Ingress Kubernetes

Depuis la version 0.8.0, Soaig peut être le contrôleur Ingress d'un cluster Kubernetes. Une équipe publie son API avec un `Ingress` standard,
dans son namespace, sans accès au portail. Les gateways la servent, avec les plugins de Soaig.

Ce mode est éteint par défaut. Quand il est éteint, rien de plus ne tourne.

!!! note "En attente du chart Helm"
    Les images de la 0.8.0 contiennent le contrôleur, mais la version du chart Helm qui le démarre n'est pas encore publiée.

## L'activer

Il faut le [chart Helm](deployment.md#installer-le-chart), avec son control plane. Mettez d'abord toutes les gateways en 0.8.0 : une plus
ancienne lit un chemin exact comme un préfixe. Ajoutez ensuite ces valeurs :

```yaml
gateway:
  ingress:
    enabled: true
  service:
    type: LoadBalancer
```

Le chart démarre un pod de plus, le contrôleur, et crée la classe `soaig`. Soaig crée le workspace `kubernetes`, qui contiendra ces API.

## Publier une API

Cet objet envoie `https://shop.example.com/orders` vers le port `http` du service `orders` :

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: orders
  namespace: shop
spec:
  ingressClassName: soaig
  tls:
    - hosts: [shop.example.com]
      secretName: shop-tls
  rules:
    - host: shop.example.com
      http:
        paths:
          - path: /orders
            pathType: Prefix
            backend:
              service:
                name: orders
                port:
                  name: http
```

```bash
kubectl --namespace shop get ingress orders       # the address of the gateways
kubectl --namespace shop describe ingress orders  # what Soaig could not serve, and why
```

La première commande donne l'adresse des gateways. La seconde dit ce que Soaig n'a pas pu servir, et pourquoi.

| Dans Kubernetes | Dans le workspace `kubernetes` |
| --- | --- |
| Le port d'un service | Un service, nommé `<namespace>.<service>.<port>` : ici `shop.orders.http` |
| Un chemin d'un `Ingress` | Une route, qui garde le chemin entier et l'hôte du client |
| `Prefix` et `Exact` | Le [`path_type`](configuration.md#quelle-route-prend-une-requete) de la route. `ImplementationSpecific` est un préfixe |
| `defaultBackend` | Une route pour tous les chemins qu'aucune autre ne prend |
| Un secret de `tls` | Un certificat du workspace |

L'erreur d'un objet n'arrête pas les autres. Un chemin dont le service n'existe pas répond `503`.

## Ajouter un plugin

Les services et les routes ne changent que dans Kubernetes. Les plugins s'ajoutent dans Soaig, sur le workspace ou sur un service. Par exemple,
pour demander une clé d'API :

1. Dans le [portail](portal.md), choisissez le workspace `kubernetes`.
2. Ouvrez le service `shop.orders.http`, puis son onglet **Plugins**.
3. Ajoutez [`key-auth`](plugins/access.md#key-auth).

Quand l'`Ingress` disparaît, un service qui a des plugins est désactivé, pas supprimé. Quand l'objet revient, l'API demande toujours sa clé.

Si quelqu'un change un service ou une route de ce workspace dans le portail, l'Admin API répond `409`, avec le code `managed_by_kubernetes`.

## Les certificats

Soaig utilise le certificat du secret nommé dans `tls`, et suit ses changements en moins d'une minute. Le secret est du type
`kubernetes.io/tls`, dans le namespace de l'`Ingress`.

[cert-manager](https://cert-manager.io) peut demander le certificat. Le solveur de son émetteur a besoin de la classe de Soaig :

```yaml
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    privateKeySecretRef:
      name: letsencrypt-account
    solvers:
      - http01:
          ingress:
            ingressClassName: soaig
```

Ajoutez ensuite l'annotation `cert-manager.io/cluster-issuer: letsencrypt` à l'`Ingress`.

!!! warning "Une clé sur tout le workspace bloque cette vérification"
    L'autorité appelle un chemin de votre hôte, sans aucune clé. Mettez [`key-auth`](plugins/access.md#key-auth) ou
    [`jwt`](plugins/access.md#jwt) sur les services, pas sur le workspace `kubernetes`.

## Choisir qui peut demander quoi

- **Les hôtes** : toute personne qui peut écrire un `Ingress` peut demander n'importe quel hôte. Donnez
  [une liste d'hôtes](admin-api.md#reserver-des-hotes-a-un-workspace) au workspace `kubernetes` pour refuser les autres.
- **Deux fois la même adresse** : l'`Ingress` le plus ancien la garde, et l'autre reçoit un événement.
- **Les droits du contrôleur** : il lit les objets `Ingress` et les services de tout le cluster. Il ne peut pas lister les secrets, mais il
  peut en lire un dont il connaît le nom, et ne demande que ceux qu'un `Ingress` nomme.
- **Les adresses** : si vous utilisez [`SOAIG_ADMIN_ALLOWED_IPS`](settings.md#qui-peut-se-connecter), ajoutez celles des pods. Le contrôleur
  appelle l'Admin API.

## Quand quelque chose s'arrête

Le contrôleur ne fait qu'écrire la configuration : le trafic ne passe jamais par lui. Sans le contrôleur ou le control plane, les gateways
servent toujours la dernière configuration. Les changements attendent leur retour.

## Venir d'un autre contrôleur

Deux contrôleurs peuvent tourner côte à côte : chacun sert sa classe.

1. Installez Soaig, et publiez une copie d'un `Ingress` avec la classe `soaig`.
2. Appelez l'adresse des gateways avec l'hôte de votre API, et comparez les réponses :
   `curl --resolve shop.example.com:443:<address> https://shop.example.com/orders`.
3. Changez le DNS de cet hôte, puis passez au suivant.

Soaig ignore les annotations `nginx.ingress.kubernetes.io/...`, et donne la liste de celles qu'il trouve dans les événements de l'objet.
Cherchez un [plugin](plugins.md) qui fait le même travail, ou un champ du [service](configuration.md).

## Les limites

- La Gateway API n'est pas encore prise en charge. Elle vient [ensuite](roadmap.md).
- Un `Ingress` a besoin de `ingressClassName: soaig`, ou que la classe de Soaig soit celle par défaut du cluster. L'ancienne annotation
  `kubernetes.io/ingress.class` n'est pas lue.
- Un joker comme `*.example.com` sert aussi `a.b.example.com`. Kubernetes ne demande que le premier niveau.
- Un service du type `ExternalName` n'est pas servi, ni une `resource` à la place d'un service.
- Pour appeler votre API en HTTPS, donnez `appProtocol: https` au port du service. Les gateways doivent faire confiance à son certificat.
