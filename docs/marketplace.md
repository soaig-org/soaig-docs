---
title: "API gateway plugin marketplace"
description: "Install a plugin of Soaig on every gateway from the admin portal, without a restart: a signed catalog on GitHub. The community joins with v1.0."
---

# Marketplace

The marketplace is a catalog of plugins, in a [Git repository](https://github.com/soaig-org/soaig-marketplace). From version 0.6.0, an
administrator installs a plugin from there on every gateway, without a restart and without building an image.

From version 0.12.0, the image of the gateway only has 14 plugins: `acl`, `correlation-id`, `cors`, `http-log`, `ip-restriction`, `jwt`,
`key-auth`, `mock`, `prometheus`, `rate-limiting`, `redirect`, `request-size-limiting`, `request-transformer` and `response-transformer`. All the
others come from the marketplace. The image stays light, and you only install what you use.

!!! note "Planned: open to the community with v1.0"
    The catalog only has official plugins for now. It waits for a stable plugin interface, so that an update of Soaig does not break the
    plugins of the community.

## Install a plugin

Update the control plane and **every gateway** to 0.6.0 first: an older gateway refuses a configuration that uses an installed plugin.
Then open the page [**Marketplace**](portal.md#install-a-plugin) of the portal, or use the [Admin API](admin-api.md):

```bash
curl -X PUT http://localhost:8001/v1/installed-plugins/mock \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -d '{}'
```

- **The newest version that works with your Soaig** is installed. Add `"version"` to choose another one, even older.
- **Only the control plane needs the Internet.** It downloads the package, checks its signature and gives it to the gateways, which check
  it again.
- **The installed plugin replaces the one of the image** with the same name. It does nothing until a workspace, a service or a route uses
  it.
- **A plugin can ask for a newer Soaig.** `waf` and `data-mapper` ask for 0.7.0. `geoip` and the newest versions of `response-cache`
  and `llm-cache` ask for 0.8.0. `oidc`, `siem`, `semantic-cache` and the newest versions of `pricing` and `token-budget` ask for 0.9.0.
  `tool-acl`, `secret-mask`, `webhook-signature`, `request-validator` and `csp` ask for 0.10.0. `scheduler` asks for 0.11.0. Update every gateway before you install one.
- **`waf` and `data-mapper` bring their engine** in their package, for amd64 and arm64. You also update the engine without a new image.
- **Nothing is updated without you.** After an update of Soaig, look at the versions of your plugins too.
- **A change that would break a configuration is refused**, and nothing changes.

`DELETE` on the same address uninstalls the plugin: the gateways use the one of their image again, if it has one. A plugin that would no
longer exist is kept while a configuration or the list of a workspace names it.

## Install the plugins that an update takes away

An update to 0.12.0 takes 23 plugins out of the image. If you use one of them, install it **before** you update: the gateways then keep the
same plugins, whatever their image.

With the `soaigctl` of the new version, list the plugins that you use and that its image does not have, then install them:

```bash
export SOAIG_ADMIN_URL=https://soaig.example.com SOAIG_ADMIN_TOKEN=…
soaigctl plugin missing
soaigctl plugin missing --install
```

If you updated first, nothing is lost. The page **Marketplace** of the portal lists what is missing, with a button that installs
everything, and the same command works. Until then, a gateway in place keeps its previous configuration, but a new one has none and answers
503.

## Without access to the Internet

On a machine that has access, copy the plugins that you need, or all of them without a name. The signatures are checked:

```bash
soaigctl plugin download --output marketplace waf geoip
```

Then carry the folder to your network:

- **With a control plane**, mount it there and give its path in `SOAIG_MARKETPLACE`. You install the plugins from the portal, as usual.
- **[Without control plane](deployment.md#without-control-plane)**, `soaigctl plugin install --from marketplace waf` puts a plugin in
  `/etc/soaig/plugins`, or in the folder of `--dir`. Do it in an image made from ours or in a volume, then name the plugin on the gateway:
  `SOAIG_PLUGINS=bundled,waf`. With access to the Internet, leave `--from` out.

## Try your own plugin

Since version 0.9.0, an administrator can also send a plugin as a file, without a catalog:

1. Write it from the [template](https://github.com/soaig-org/soaig-plugin-template), then run `tools/pack.sh`. It makes a `.tar.gz` archive
   with one folder, which has the name of the plugin.
2. On the gateways that try it, add `uploaded` to `SOAIG_PLUGINS`: `bundled,installed,uploaded`. The other gateways refuse it.
3. On the page **Marketplace** of the portal, click **Send a plugin**. Choose the file, then the workspaces that may use it. The window says
   which gateways accept it.

After a change, click **Replace** and send the new file, even with the same version. The gateways load it without a restart. The same works
with the [Admin API](admin-api.md):

```bash
curl -X POST "http://localhost:8001/v1/installed-plugins?workspace=staging" \
  -H "Authorization: Bearer $SOAIG_ADMIN_TOKEN" -H "Content-Type: application/gzip" \
  --data-binary @translator-0.1.0.tar.gz
```

- **A warning icon follows this plugin** everywhere in the portal, because nobody certified it. The audit log keeps who sent which file.
- **It needs a name of its own**, not the one of an official or installed plugin.
- **It is written in Lua only**: an archive with a program is refused.

!!! warning "Nobody checked this code"
    It sees all the traffic of the gateway, and a plugin that never ends blocks the whole gateway, with all its workspaces. Try it on a
    [cluster](deployment.md#separate-the-projects) of its own. On a gateway with `uploaded`, whoever takes the control
    plane can run code: do not add it where nobody tries plugins.

    A gateway that refuses the plugin keeps its previous configuration as long as one of its routes uses it. Remove the plugin from the
    routes before you take `uploaded` away.

## Use another catalog

| Setting | What it does |
| --- | --- |
| `SOAIG_MARKETPLACE` | On the control plane: the address of your own catalog, or a folder that holds it with its packages, for a network without the Internet. `off` installs nothing |
| `SOAIG_MARKETPLACE_KEYS` | On the control plane and on every gateway: files with the public keys of the other marketplaces that you trust |

!!! warning "Give the key to every gateway first"
    A gateway that does not have the key refuses every new configuration once such a plugin is installed. Whoever holds the private key can
    run code in your gateways.

## Add your plugin

The marketplace opens to the community with v1.0. The code of a plugin stays in the repository of its author, who keeps the ownership and
the maintenance. Here is how it will go:

1. **Write it**: create a public repository from
   [soaig-plugin-template](https://github.com/soaig-org/soaig-plugin-template), with tests and a license.
2. **Propose it**: open a pull request that adds a few lines to `plugins.yaml`.
3. **Checks**: the package is built from your commit, and its tests run.
4. **Review**: a maintainer reads the code of each version, not only of the first one.
5. **Publication**: the marketplace signs the package and adds it to the catalog.

```yaml
plugins:
  - name: hello
    repository: https://github.com/you/soaig-plugin-hello
    path: plugin
    license: Apache-2.0
    versions:
      - version: 0.1.0
        commit: "3f1c0de5b7a94e2286d0c1f8a97b3e5d4c6f7081"
```

The commit is exact. If you change your repository, nothing changes for the users until a new pull request.
The [guide of the marketplace](https://github.com/soaig-org/soaig-marketplace/blob/main/CONTRIBUTING.md) has each
step in detail, with what the review refuses.

## Official or community

| Level | Review | Where the code lives | To install one |
| --- | --- | --- | --- |
| Official | Written and tested by the Soaig team | Repositories of `soaig-org` | Nothing to do |
| Community | Automated checks, then a maintainer reads each version | Repository of the author | The operator of the gateway accepts the plugins of the community |

!!! warning "Plugins of third parties"
    Soaig is not responsible for the code of a plugin of a third party, which sees all the traffic of the
    gateway. Install it only if you trust its author.

The review lowers the risk, it does not remove it. For sensitive data, prefer a cluster of gateways without any plugin
of a third party.
