#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = ["pillow==12.1.0", "playwright==1.63.0"]
# ///
"""Takes the screenshots of the portal manual (docs/portal.md), in each language and color scheme.

It starts the published images with compose.yaml, fills them with an online shop, sends real
traffic, then writes docs/assets/portal/<language>/<name>-<scheme>.webp. It needs Docker.

Usage: tools/screenshots/capture.py [name...]
Without a name, it takes all of them, in about seven minutes: the chart of the fleet covers five.
PLAYWRIGHT_CHROMIUM is the path of a browser, to use instead of the one of Playwright.
"""

import http.client
import io
import itertools
import json
import math
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image
from playwright.sync_api import expect, sync_playwright

VERSION = "0.12.0"
HERE = Path(__file__).parent
IMAGES = HERE.parents[1] / "docs/assets/portal"
ADMIN_API = "http://localhost:18001"
PORTAL = f"{ADMIN_API}/portal/"
GATEWAY_PORTS = (18101, 18102, 18103)
# One for each gateway: who calls the APIs through it.
CALLERS = ("mobile-app", "web-shop", "acme")
VARIANTS = list(itertools.product(("en", "fr"), ("light", "dark")))
SCREEN = {"width": 1280, "height": 800}
CHART_SECONDS = 310
# What shop.yaml and the screens use, and that the image of the gateway does not have.
MARKETPLACE_PLUGINS = ("data-mapper", "geoip", "llm-proxy", "mcp", "pricing", "token-budget", "under-attack", "waf")
WORKSPACE = "production"
NEW_KEY = "mobile-app-2027"
# What the plugin waf finds on the route of the catalog, which only detects.
ATTACKS = (
    "/catalog?search=1%27%20OR%20%271%27=%271",
    "/catalog?search=%3Cscript%3Ealert(1)%3C/script%3E",
    "/catalog?image=../../../../etc/passwd",
)

# First addresses of large networks, which nobody uses, for their country.
CLIENTS = (
    *("90.0.0.0", "53.0.0.0", "90.0.0.0", "73.0.0.0", "90.0.0.0", "24.48.0.0", "82.64.0.0", "53.0.0.0"),
    *("90.0.0.0", "73.0.0.0", "80.24.0.0", "90.0.0.0", "177.0.0.0", "133.0.0.0", "73.0.0.0", "49.32.0.0"),
)
# Kept for the documentation: the attacks come from nobody.
ATTACKERS = ("192.0.2.14", "198.51.100.7", "203.0.113.66")
FILTER = """{
  id: .order.number,
  total: ([.order.items[] | .price * .quantity] | add)
}"""
ORDER = """{
 "order": {
  "number": 42,
  "items": [
   {"price": 49.9, "quantity": 2},
   {"price": 12.5, "quantity": 1}
  ]
 }}"""

# How many times each person calls the model: 2,242 tokens a call, 100,000 a day for a person.
MODEL_CALLS = {"emma": 50, "noah": 38, "lina": 17, "support-bot": 260}

ADMIN_TOKEN = secrets.token_hex(24)
PASSWORDS = {name: secrets.token_urlsafe(18) for name in ("camille", "lucas", "sarah")}


# ===== Platform =====


def compose(*arguments, **options):
    environment = os.environ | {
        "SOAIG_VERSION": VERSION,
        "SOAIG_ADMIN_TOKEN": ADMIN_TOKEN,
        "SOAIG_POSTGRES_PASSWORD": secrets.token_hex(24),
    }
    return subprocess.run(
        ["docker", "compose", "-f", HERE / "compose.yaml", *arguments], env=environment, check=True, **options
    )


def call(method, path, body=None, token=ADMIN_TOKEN):
    """Calls the Admin API. A text is sent as it is, anything else as JSON."""
    data = body.encode() if isinstance(body, str) else None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(ADMIN_API + path, data, {"Authorization": f"Bearer {token}"}, method=method)
    try:
        with urllib.request.urlopen(request) as response:
            content = response.read()
    except urllib.error.HTTPError as error:
        sys.exit(f"{method} {path}: {error.code} {error.read().decode()}")
    return json.loads(content) if content else None


def sign_in(name):
    return call("POST", "/v1/session", {"name": name, "password": PASSWORDS[name]})["token"]


def make_certificate(host):
    """A certificate that nobody trusts, for the page that lists the ones of a workspace."""
    command = ["openssl", "req", "-x509", "-noenc", "-days", "90", "-keyout", "-"]
    key = ["-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256"]
    names = ["-subj", f"/CN={host}", "-addext", f"subjectAltName=DNS:{host}"]
    output = subprocess.run([*command, *key, *names], capture_output=True, check=True, text=True).stdout
    private_key, begin, certificate = output.partition("-----BEGIN CERTIFICATE-----")
    return {"certificate": begin + certificate, "private_key": private_key}


def fill():
    """Creates the shop as its team would do it, so that the audit log has a history.

    Returns the session of the administrator and the API key of each consumer that calls the gateways.
    """
    for plugin in MARKETPLACE_PLUGINS:
        call("PUT", f"/v1/installed-plugins/{plugin}", {})
    for workspace in (WORKSPACE, "staging"):
        call("POST", "/v1/workspaces", {"name": workspace})
    people = {
        "camille": {"last_name": "Moreau", "administrator": True},
        "lucas": {"last_name": "Bernard", "roles": {"*": "viewer", WORKSPACE: "editor", "staging": "editor"}},
        "sarah": {"last_name": "Petit", "roles": {WORKSPACE: "viewer"}},
    }
    for name, person in people.items():
        profile = {"first_name": name.capitalize(), "email": f"{name}@example.com"}
        call("POST", "/v1/users", {"name": name, "password": PASSWORDS[name], **profile, **person})

    camille, lucas = sign_in("camille"), sign_in("lucas")
    call("PUT", f"/v1/workspaces/{WORKSPACE}", {"manager": "lucas", "hosts": ["api.example.com"]}, camille)
    shop = f"/v1/workspaces/{WORKSPACE}"
    call("PUT", f"{shop}/config", (HERE / "shop.yaml").read_text(), camille)
    keys = {
        consumer: call("POST", f"{shop}/keys", {"name": f"{consumer}-2026", "consumer": consumer}, lucas)["key"]
        for consumer in (*CALLERS, *MODEL_CALLS)
    }
    quota = {
        "name": "orders-quota",
        "plugin": "rate-limiting",
        "route": "orders",
        "config": {"limits": [{"window": "second", "limit": 250}, {"window": "day", "limit": 1_000_000}]},
    }
    call("PUT", f"{shop}/plugins/orders-quota", quota, lucas)
    for name, days, scope in (("ci-deployment", 90, {}), ("agent", 30, {"scope": "monitoring"})):
        expiry = time.strftime("%Y-%m-%dT00:00:00Z", time.gmtime(time.time() + days * 86_400))
        call("POST", "/v1/me/tokens", {"name": name, "expires_at": expiry, **scope}, camille)
    call("PUT", "/v1/alerts", {"addresses": ["platform@example.com"], "min_severity": "warning"}, camille)
    services = [{"service": name.lower(), "name": name} for name in ("Orders", "Catalog", "Payments")]
    call("PUT", f"{shop}/certificates/api", make_certificate("api.example.com"), camille)
    status_page = {"title": "Example shop", "time_zone": "Europe/Paris", "services": services}
    call("PUT", f"{shop}/status-page", status_page, camille)
    return camille, keys


def send_traffic(port, key):
    """Calls the APIs through a gateway, with a rate that goes up and down. Never returns."""
    usual = ["/orders/42", "/catalog/shoes", "/orders", "/catalog", "/payments/7"] * 12 + ["/payments/refunds"]
    paths = [path for attack in ATTACKS for path in (attack, *usual * 4)]
    headers = {"Host": "api.example.com", "X-API-Key": key, "User-Agent": "shop/3.2", "Accept": "*/*"}
    clients, attackers = itertools.cycle(CLIENTS), itertools.cycle(ATTACKERS)
    connection = http.client.HTTPConnection("localhost", port)
    for path in itertools.cycle(paths):
        started = time.monotonic()
        address = next(attackers if path in ATTACKS else clients)
        try:
            connection.request("GET", path, headers=headers | {"X-Forwarded-For": address})
            connection.getresponse().read()
        except OSError:
            connection.close()
            time.sleep(1)
        rate = 45 + 18 * math.sin(started / 40 + port) + 7 * math.sin(started / 13)
        time.sleep(max(0, 1 / rate - (time.monotonic() - started)))


def is_known(connection, headers):
    """Tells if the gateway has received the key of the consumer."""
    connection.request("GET", "/assistant/token-budget", headers=headers)
    response = connection.getresponse()
    response.read()
    return response.status == http.HTTPStatus.OK


def call_model(keys):
    """Uses the tokens of the consumers through one gateway: without Redis, each gateway counts alone."""
    question = json.dumps({"model": "demo", "messages": [{"role": "user", "content": "Where is my order?"}]})
    connection = http.client.HTTPConnection("localhost", GATEWAY_PORTS[0])
    for consumer, calls in MODEL_CALLS.items():
        headers = {"Host": "api.example.com", "X-API-Key": keys[consumer], "Content-Type": "application/json"}
        while not is_known(connection, headers):
            time.sleep(1)
        for _ in range(calls):
            connection.request("POST", "/assistant/chat/completions", question, headers)
            connection.getresponse().read()


# ===== Screens: each function brings a page to the state to show =====


def open_path(page, path):
    page.goto(PORTAL + path)
    page.locator("h1").wait_for()
    page.wait_for_load_state("networkidle")


def sign_in_page(page):
    page.evaluate("sessionStorage.clear()")
    command = ("exec", "-T", "control-plane", "soaig-control-plane", "admin-link")
    link = compose(*command, capture_output=True, text=True).stdout
    page.goto(PORTAL + re.search(r"#admin-link=\S+", link)[0])
    page.locator("form input").nth(2).wait_for()


def palette(page):
    open_path(page, f"w/{WORKSPACE}/routes")
    page.keyboard.press("Control+k")
    page.get_by_role("combobox").last.fill("orders")


def new_gateway(page):
    open_path(page, "gateways/+new")
    page.locator("form input:not([type=radio])").first.fill("paris-3")
    page.locator("form button[type=submit]").click()
    page.get_by_role("dialog").locator("pre, code").first.wait_for()


def publish(page):
    open_path(page, f"w/{WORKSPACE}/+publish")
    fields = page.locator("form input:not([type=radio])")
    fields.nth(0).fill("https://invoices.example.com")
    fields.nth(1).fill("/invoices")


def new_service(page):
    open_path(page, f"w/{WORKSPACE}/services/+new")
    fields = page.locator("form input:not([type=checkbox])")
    fields.nth(0).fill("invoices")
    fields.nth(1).fill("invoices.internal")
    fields.nth(2).fill("8080")


def route(page):
    open_path(page, f"w/{WORKSPACE}/routes/orders")


def code(page):
    route(page)
    page.get_by_role("button", name="Code", exact=True).click()
    page.get_by_role("dialog").locator("pre").wait_for()


def order(page):
    open_path(page, f"w/{WORKSPACE}/routes/orders?tab=plugins")
    page.locator("main li, main tbody tr").first.wait_for()


def plugins(page):
    open_path(page, f"w/{WORKSPACE}/plugins/+new")
    page.locator(".catalog").first.wait_for()


def quota(page):
    open_path(page, f"w/{WORKSPACE}/plugins/orders-quota")


def key(page):
    keys = f"/v1/workspaces/{WORKSPACE}/keys"
    if any(existing["name"] == NEW_KEY for existing in call("GET", keys)["items"]):
        call("DELETE", f"{keys}/{NEW_KEY}")
    open_path(page, f"w/{WORKSPACE}/keys/+new")
    page.locator("form input").first.fill(NEW_KEY)
    page.locator("form select").first.select_option("mobile-app")
    page.locator("form button[type=submit]").click()
    page.get_by_role("dialog").locator("code").wait_for()


def configuration(page):
    open_path(page, f"w/{WORKSPACE}/+configuration")
    file = page.locator("textarea")
    yaml = file.input_value()
    file.fill(yaml.replace("limit: 250", "limit: 400").replace("web-shop-2026", "web-shop-2027"))
    page.locator(".form-footer .primary").click()
    page.locator(".changes").wait_for()
    expect(page.locator(".editor-status p").first).not_to_have_text(re.compile("…$"))  # still checking
    page.locator(".form-footer").scroll_into_view_if_needed()


def infrastructure(page):
    open_path(page, "infrastructure")
    page.locator('main a[href*="/consumers/"]').first.wait_for()


def attacks(page):
    open_path(page, f"security/{WORKSPACE}/catalog")
    page.locator("main table").last.wait_for()


def under_attack(page):
    open_path(page, "security")
    page.locator("main button", has_text=re.compile("(Under attack|sous attaque)…$")).click()
    page.get_by_role("dialog").wait_for()


def alerts(page):
    open_path(page, "alerts")
    page.locator("main textarea").wait_for()


def status_page(page):
    open_path(page, f"workspaces/{WORKSPACE}?tab=status-page")
    page.locator(".published-page").wait_for()


def marketplace(page):
    open_path(page, "marketplace")
    page.locator("main table").first.wait_for()


def quotas(page):
    open_path(page, f"quotas?workspace={WORKSPACE}")
    expect(page.locator("tbody tr")).to_have_count(len(MODEL_CALLS), timeout=30_000)  # reported every 5 seconds


def costs(page):
    open_path(page, f"costs?workspace={WORKSPACE}")
    page.locator("main table").first.wait_for()


def countries(page):
    open_path(page, "")
    page.locator(".countries").wait_for()
    page.locator(".countries").evaluate("section => scrollTo(0, section.offsetTop - 90)")


def workspace(page):
    open_path(page, f"workspaces/{WORKSPACE}?tab=allowed-plugins")
    page.get_by_role("radio").last.check()


def manager(page):
    open_path(page, f"workspaces/{WORKSPACE}?tab=manager")
    page.locator("main select").wait_for()


def certificates(page):
    open_path(page, f"workspaces/{WORKSPACE}?tab=certificates")
    page.locator(".certificates table").first.wait_for()


def settings(page):
    open_path(page, "settings")
    page.locator("main table").wait_for()


def mapper(page):
    open_path(page, f"w/{WORKSPACE}/plugins/+new?plugin=data-mapper")
    page.get_by_role("checkbox", name=re.compile("^(Request|Requête)")).check()
    trial = page.locator(".filter").first
    trial.locator("textarea").nth(0).fill(FILTER)
    trial.locator("textarea").nth(1).fill(ORDER)
    expect(trial.locator("textarea").nth(2)).not_to_have_value("")
    trial.locator("textarea").nth(2).focus()
    trial.locator("textarea").nth(1).evaluate("example => example.scrollTo(0, 0)")
    trial.evaluate("filter => scrollTo(0, filter.getBoundingClientRect().top + scrollY - 260)")


def agents(page):
    open_path(page, f"w/{WORKSPACE}/services/catalog/+mcp")
    page.locator("textarea").fill((HERE / "catalog.openapi.yaml").read_text())
    page.locator("main button.primary").click()
    page.locator(".mcp-tools").wait_for()


def user(page):
    open_path(page, "users/lucas?tab=role")


def account(page):
    open_path(page, "account")


def audit(page):
    open_path(page, f"audit?workspace={WORKSPACE}")


def change(page):
    open_path(page, f"audit?workspace={WORKSPACE}&kind=plugin&name=orders-quota")
    page.locator(".row-actions button").first.click()


SCREENS = {
    # The log first: the screen of the key adds changes to it
    "audit": audit,
    "change": change,
    "palette": palette,
    "publish": publish,
    "new-gateway": new_gateway,
    "service": new_service,
    "route": route,
    "code": code,
    "order": order,
    "plugins": plugins,
    "quota": quota,
    "configuration": configuration,
    "infrastructure": infrastructure,
    "agents": agents,
    "mapper": mapper,
    "attacks": attacks,
    "under-attack": under_attack,
    "quotas": quotas,
    "costs": costs,
    "countries": countries,
    "workspace": workspace,
    "manager": manager,
    "certificates": certificates,
    "status-page": status_page,
    "marketplace": marketplace,
    "alerts": alerts,
    "settings": settings,
    "user": user,
    "account": account,
    "key": key,
    # Last: it closes the session
    "sign-in": sign_in_page,
}
# They need the traffic that one page has seen for a while.
FLEET_SCREENS = ("fleet", "gateway")


# ===== Captures =====


def save(page, name, language, scheme):
    page.wait_for_timeout(400)  # the end of the transitions
    target = IMAGES / language / f"{name}-{scheme}.webp"
    target.parent.mkdir(parents=True, exist_ok=True)
    Image.open(io.BytesIO(page.screenshot())).save(target, quality=86, method=6)
    print(target.relative_to(IMAGES), f"{target.stat().st_size // 1024} KB")


def new_page(browser, token, language, scheme):
    context = browser.new_context(
        viewport=SCREEN, device_scale_factor=2, locale=language, timezone_id="Europe/Paris", color_scheme=scheme
    )
    preferences = {"soaig.language": language, "soaig.theme": scheme, "soaig.workspace": WORKSPACE}
    context.add_init_script(
        f"for (const [key, value] of Object.entries({json.dumps(preferences)})) localStorage.setItem(key, value);"
    )
    page = context.new_page()
    page.goto(PORTAL)
    page.evaluate("token => sessionStorage.setItem('soaig.token', token)", token)
    page.set_default_timeout(20_000)
    return page


def capture_screens(pages, names):
    """Takes a screen in every variant before the next one: the first ones do not see what the last ones change."""
    for name in names:
        for (language, scheme), page in pages.items():
            SCREENS[name](page)
            if name != "sign-in":
                page.locator(".sidebar .version").wait_for()
            save(page, name, language, scheme)


def capture_fleet(page, names):
    """Stays in the same page, which would forget the traffic if it was loaded again."""
    for name in names:
        if name == "gateway":
            page.locator('tbody a[href*="/gateways/"]').first.click()
            page.evaluate("scrollTo(0, 120)")  # down to the health of the targets
        for language, scheme in VARIANTS:
            preferences = page.locator(".preferences select")
            preferences.nth(0).select_option(language)
            preferences.nth(1).select_option(scheme)
            chart = page.locator(".chart-plot").bounding_box()
            page.mouse.move(chart["x"] + chart["width"] * 0.72, chart["y"] + chart["height"] / 2)
            save(page, name, language, scheme)


def main(names):
    unknown = set(names) - {*SCREENS, *FLEET_SCREENS}
    if unknown:
        sys.exit(f"Unknown screens: {', '.join(sorted(unknown))}")
    screens = [name for name in SCREENS if not names or name in names]
    fleet_screens = [name for name in FLEET_SCREENS if not names or name in names]
    try:
        compose("up", "--detach", "--wait", "postgres", "control-plane", "paris-1", "paris-2", "frankfurt-1", "apis")
        token, keys = fill()
        for port, consumer in zip(GATEWAY_PORTS, CALLERS, strict=True):
            threading.Thread(target=send_traffic, args=(port, keys[consumer]), daemon=True).start()
        call_model(keys)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM"))
            started = time.monotonic()
            if fleet_screens:
                fleet = new_page(browser, token, "en", "light")
                open_path(fleet, "")
            pages = {(language, scheme): new_page(browser, token, language, scheme) for language, scheme in VARIANTS}
            capture_screens(pages, screens)
            if fleet_screens:
                fleet.wait_for_timeout(max(0, CHART_SECONDS - (time.monotonic() - started)) * 1000)
                capture_fleet(fleet, fleet_screens)
    finally:
        compose("down", "--volumes")


if __name__ == "__main__":
    main(sys.argv[1:])
