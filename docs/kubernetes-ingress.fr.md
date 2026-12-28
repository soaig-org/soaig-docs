---
title: "Contrôleur Ingress pour Kubernetes"
description: "Servez les objets Ingress de Kubernetes avec Soaig : routes, certificats de cert-manager, clés d'API ou limites ajoutées avec ses plugins."
---

# Ingress Kubernetes

Depuis la version 0.8.0, Soaig peut être le contrôleur Ingress d'un cluster Kubernetes. Une équipe publie son API avec un `Ingress` standard,
dans son namespace, sans accès au portail. Les gateways la servent, avec les plugins de Soaig.

Ce mode est éteint par défaut. Quand il est éteint, rien de plus ne tourne.

!!! warning "Restez en 0.9.0 pour l'utiliser"
    Avec la version 0.10.0, le contrôleur peut ne pas réussir à joindre le control plane, selon la façon dont celui-ci a démarré : vos
    changements dans Kubernetes n'arrivent alors pas aux gateways. C'est un [défaut connu](https://github.com/soaig-org/soaig-core/issues/243). Le chart Helm 0.8.0 installe la 0.9.0, qui ne
    l'a pas.

## L'activer

Il faut le [chart Helm](deployment.md#installer-le-chart) 0.6.0 ou plus récent, avec son control plane. Mettez d'abord toutes les gateways en 0.8.0 : une plus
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

## Gateway API

La version 0.10.0 apporte une première version de la [Gateway API](https://gateway-api.sigs.k8s.io), qui succède à `Ingress` : l'opérateur du
cluster déclare une `Gateway`, et chaque équipe ses routes.

**Ne comptez pas encore dessus** : elle a le [défaut du contrôleur de la 0.10.0](https://github.com/soaig-org/soaig-core/issues/243), et le chart Helm 0.8.0 n'a pas de valeur pour l'allumer.
Elle est éteinte par défaut, derrière l'option `--gateway-controller` du contrôleur. Voici ce qu'elle fait.

| Objet | Ce que Soaig en fait |
| --- | --- |
| `GatewayClass` | Sert celles qui portent son `controllerName` |
| `Gateway` | Ouvre ses écoutes sur les ports HTTP et HTTPS du service des gateways, avec leurs certificats |
| `HTTPRoute` | Crée les routes : hôtes, chemins, méthodes, en-têtes, et poids entre plusieurs services. Ajoute, remplace ou retire des en-têtes de la requête, et redirige vers un autre schéma, hôte ou port |
| `ReferenceGrant` | Permet à une route ou à une `Gateway` d'utiliser un service ou un secret d'un autre namespace |

- **Tout ou rien** : les délais, les chemins réécrits, les expressions régulières et les paramètres d'URL ne sont pas pris en charge. Un
  `HTTPRoute` qui en demande un est refusé en entier, et son statut dit pourquoi.
- **Une seule flotte** : une `Gateway` ne crée pas de gateways. Toutes partagent les mêmes et la même adresse, et ne sont pas isolées entre elles.
- **Un service qui ne peut pas marcher** : quand une règle en a plusieurs, les autres prennent sa part.
- **Avant un `Ingress`** : pour le même hôte et le même chemin, l'`HTTPRoute` gagne.

La conformité est partielle. Parmi les tests officiels du profil `GATEWAY-HTTP`, version 1.7.1, les 39 tests de base lancés réussissent. Un a été
sauté, `HTTPRouteMultipleGateways`, qu'une flotte partagée ne peut pas réussir.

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

- Un `Ingress` a besoin de `ingressClassName: soaig`, ou que la classe de Soaig soit celle par défaut du cluster. L'ancienne annotation
  `kubernetes.io/ingress.class` n'est pas lue.
- Un joker comme `*.example.com` sert aussi `a.b.example.com`. Kubernetes ne demande que le premier niveau.
- Un service du type `ExternalName` n'est pas servi, ni une `resource` à la place d'un service.
- Pour appeler votre API en HTTPS, donnez `appProtocol: https` au port du service. Les gateways doivent faire confiance à son certificat.
