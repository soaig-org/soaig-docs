---
title: Surveillance et alertes
description: "Laissez Soaig trouver ce qui ne va pas : gateway muette, service en échec, vague d'attaques. Par e-mail, dans Prometheus ou votre agent IA."
---

# Surveillance et alertes

Le control plane connaît l'état de chaque gateway, les réponses de vos services et les attaques qui arrivent. Il peut chercher
lui-même les problèmes, et vous les signaler par e-mail, ou les signaler à Prometheus ou à un agent IA. Tout cela est désactivé par
défaut, et demande la version 0.5.0.

## L'activer

Réglez `SOAIG_MONITORING=on` sur le control plane. Il applique alors des règles fixes toutes les 10 secondes. Un problème s'ouvre
quand deux passages de suite le voient, et se termine après trois minutes sans lui.

| Gravité | Ce qu'il trouve |
| --- | --- |
| `critical` | Un cluster sans aucune gateway en ligne. Un service dont tous les contrôles de santé échouent, ou qui échoue à la moitié de ses requêtes |
| `critical` | Un certificat qui a expiré : celui d'un [workspace](admin-api.md#donner-un-certificat-a-un-workspace), celui posé en fichier sur une gateway, ou celui qui la relie au control plane |
| `warning` | Une gateway muette, [saturée](operations.md#surveiller-la-charge), ou qui refuse sa configuration |
| `warning` | Une vague d'attaques, des attaques que le WAF ne fait que détecter, dix adresses bannies ou plus |
| `warning` | Beaucoup de mauvais mots de passe sur le control plane, une gateway refusée |
| `warning` | Un de ces certificats qui expire dans moins de 14 jours, celui du control plane, un certificat automatique impossible à obtenir |
| `info` | Une gateway à mettre à jour, un nouvel administrateur, 90 % d'un budget de tokens consommé |

`GET /v1/problems` en donne la liste, et `?state=all` ajoute ceux qui se sont terminés depuis sept jours. Chaque utilisateur voit
les problèmes des workspaces qu'il lit. Les mauvais mots de passe, les gateways refusées et les nouveaux administrateurs sont
réservés aux administrateurs.

Les certificats entre les gateways et le control plane [se renouvellent tout seuls](deployment.md#avec-des-fichiers-plutot-que-des-jetons) :
une alerte sur l'un d'eux signifie que cela a échoué. Quand un certificat dure moins de six semaines, l'alerte arrive dans
le dernier tiers de sa vie.

## Créer un jeton qui ne fait que surveiller

Prometheus et un agent n'ont pas besoin de lire votre configuration. Donnez-leur un jeton de portée `monitoring` : il ouvre les
problèmes, les métriques et le serveur MCP, et rien d'autre. Dans le [portail](portal.md#votre-compte), ouvrez votre compte, créez un
jeton et choisissez **Surveillance seulement**. L'[Admin API](admin-api.md) fait de même, avec le jeton d'un utilisateur :

```bash
curl http://localhost:8001/v1/me/tokens -H "Authorization: Bearer $TOKEN_OF_THE_USER" \
  -d '{"name": "agent", "scope": "monitoring", "expires_at": "2027-06-30T00:00:00Z"}'
```

!!! warning "Avant de revenir à une version plus ancienne"
    Supprimez ces jetons. Un control plane en 0.4.0 ne connaît pas leur portée, et leur donne tous les droits de leur utilisateur.

## Recevoir un e-mail

Vous recevez un e-mail quand un problème commence, et un quand il se termine. Donnez un serveur de messagerie au control plane :

| Variable | Valeur |
| --- | --- |
| `SOAIG_SMTP_SERVER` | Adresse du serveur, comme `smtp.example.com:587`. Active aussi la surveillance |
| `SOAIG_SMTP_FROM` | Adresse qui envoie les e-mails |
| `SOAIG_SMTP_USERNAME`, `SOAIG_SMTP_PASSWORD` | Compte sur ce serveur, s'il en demande un |
| `SOAIG_SMTP_TLS` | `off` accepte un serveur sans TLS, et alors aucun mot de passe |

Choisissez ensuite qui reçoit les problèmes, et à partir de quelle gravité. Dans le portail, la page **Alertes par email** vaut pour
tous les workspaces et pour le control plane lui-même, et l'onglet du même nom pour un seul workspace. Avec l'Admin API :

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default/alerts \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"addresses": ["team@example.com"], "min_severity": "critical"}'
```

`/v1/alerts` vaut pour tous les workspaces. Chaque nouvelle adresse reçoit un premier
email : il prouve que les e-mails partent. Une liste vide les arrête.

Quand le serveur de messagerie refuse les e-mails, seuls les journaux du control plane le disent. Quand le control plane est arrêté,
aucun e-mail ne part : surveillez-le depuis ailleurs, comme ci-dessous.

## Publier une page de statut

Montrez aux clients de vos API ce qui fonctionne, sur une page qui ne demande pas de compte. Chaque workspace a la sienne, fermée par
défaut. Elle demande `SOAIG_MONITORING=on` et la version 0.6.0. Un administrateur choisit les services, et le nom que lit le
public, dans l'onglet **Page de statut** du workspace dans le portail, ou avec l'Admin API :

```bash
curl -X PUT http://localhost:8001/v1/workspaces/default/status-page \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" \
  -d '{"title": "My shop", "time_zone": "Europe/Paris",
       "services": [{"service": "orders", "name": "Payment"}]}'
```

La réponse donne le `path` de la page, comme `/status/<token>`. Toute personne qui a ce lien lit la page. `DELETE` sur la même adresse
la ferme en 10 secondes environ, et ce lien ne fonctionne plus jamais.

La page montre l'état de chaque service, sa disponibilité et ses incidents sur 30 jours. Elle ne montre jamais une
adresse, le nom d'un service dans Soaig, le trafic, le détail des erreurs ou les attaques.

La page est en français ou en anglais, selon le navigateur. Elle n'a aucun script et ne charge rien depuis un autre site.

!!! warning "N'ouvrez que `/status/`"
    La page est sur le port de l'Admin API, qui reste privé. Sur votre reverse proxy, ouvrez au public les chemins qui commencent par
    `/status/`, et rien d'autre. `SOAIG_ADMIN_ALLOWED_IPS` ne s'y applique pas.

- **Un service est en panne** quand tous ses contrôles de santé échouent, ou quand la moitié de ses requêtes échoue. Un service que
  personne n'appelle et qui n'a pas de [contrôle de santé](operations.md#controles-de-sante) ne paraît jamais en panne.
- **Une interruption de moins de 10 secondes environ** peut passer inaperçue.
- **La page s'arrête avec le control plane**, même si les gateways servent encore. Quand aucune gateway ne donne de nouvelles au control
  plane, l'état est inconnu.

## Alerter avec Prometheus

[Prometheus lit le control plane](integrations.md#metriques-prometheus-et-grafana). La métrique `soaig_problems` compte les
problèmes ouverts par type, gravité, workspace et cluster. La seconde règle vous dit que le control plane lui-même est muet :

```yaml
groups:
  - name: soaig-problems
    rules:
      - alert: SoaigProblem
        expr: sum by (kind, workspace, cluster) (soaig_problems{severity="critical"}) > 0
      - alert: SoaigControlPlaneSilent
        expr: absent(up{job="soaig-control-plane"} == 1)
        for: 2m
```

## Interroger votre agent IA

Réglez `SOAIG_MCP=on` sur le control plane. Cela active aussi la surveillance, et ouvre `/mcp` sur le port de l'Admin API. Un agent
qui parle le [Model Context Protocol](https://modelcontextprotocol.io) peut alors chercher une cause, par exemple Claude Code :

```bash
claude mcp add --transport http soaig http://localhost:8001/mcp \
  --header "Authorization: Bearer $TOKEN_OF_THE_AGENT"
```

| Outil | Ce que l'agent apprend |
| --- | --- |
| `list_problems` | Ce qui ne va pas maintenant |
| `get_fleet` | L'état et la charge des gateways |
| `get_services` | Les requêtes, les erreurs et les contrôles de santé des services |
| `get_attacks` | Les requêtes suspectes depuis 24 heures, et les adresses bannies |
| `list_changes` | Qui a changé quoi, sans les valeurs |
| `get_token_budgets` | Ce que chaque consumer a consommé de ses tokens |

Vous pouvez demander : « Pourquoi le service catalog échoue-t-il, et qu'est-ce qui a changé juste avant ? »

- **L'agent ne fait que lire.** Aucun outil ne modifie quoi que ce soit. Il voit ce que voit l'utilisateur de son jeton.
- **Ce qu'écrit un attaquant est écarté.** Les réponses laissent de côté les chemins et les champs des requêtes, qui pourraient
  contenir des instructions pour le modèle. Vous les lisez dans le [portail](portal.md#lire-ce-que-trouve-le-waf).
- **Le jeton d'administration est refusé** sur `/mcp` : utilisez le jeton d'un utilisateur.

Pour être prévenu sans demander, laissez l'agent appeler `list_problems` à intervalle régulier. Les agents qui connaissent
l'extension [Events](https://github.com/modelcontextprotocol/modelcontextprotocol), encore en bêta, peuvent suivre
`problem.opened` et `problem.closed`.

!!! note "Différent du plugin `mcp`"
    Le plugin [`mcp`](plugins/ai.md#mcp) offre *vos API* aux agents, sur la gateway. Ce serveur montre *Soaig lui-même*, sur le
    port privé du control plane.
