#!/usr/bin/env python3
"""Generates the static site from tools/apps.json. Run: python3 tools/build.py"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APPS = json.loads((ROOT / "tools" / "apps.json").read_text())
SUPPORT = "support@swiftappstudios.com"
UPDATED = "December 12, 2026"
# Retired app keys and the app that replaced each one.
RETIRED = {"ai": "core", "local": "core"}

CSS = """
:root{--bg:#0b0d12;--card:#141821;--line:#232838;--text:#eef1f7;--muted:#9aa3b5;--accent:#4f8cff;--accent2:#22d3ee}
@media (prefers-color-scheme: light){:root{--bg:#f6f7fb;--card:#fff;--line:#e3e6ee;--text:#11141b;--muted:#5b6475}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 -apple-system,BlinkMacSystemFont,"SF Pro Text","Helvetica Neue",Arial,sans-serif}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1080px;margin:0 auto;padding:0 24px}
header{display:flex;justify-content:space-between;align-items:center;padding:22px 0;border-bottom:1px solid var(--line)}
.brand{font-weight:700;font-size:1.1rem;color:var(--text)}.brand span{color:var(--accent)}
nav a{margin-left:20px;color:var(--muted);font-size:.95rem}
.hero{padding:72px 0 48px;text-align:center}
.badge{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:4px 14px;color:var(--muted);font-size:.85rem}
h1{font-size:clamp(2rem,5vw,3.3rem);line-height:1.1;margin:18px 0 14px;letter-spacing:-.02em}
h1 em{font-style:normal;background:linear-gradient(90deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:var(--muted);max-width:640px;margin:0 auto;font-size:1.1rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px;padding:24px 0 64px}
.card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px;display:flex;flex-direction:column;gap:10px;color:var(--text)}
.card:hover{text-decoration:none;border-color:var(--accent)}
.icon{width:46px;height:46px;border-radius:12px;display:grid;place-items:center;font-size:1.4rem;color:#fff;background:linear-gradient(135deg,var(--accent),var(--accent2));overflow:hidden}
.icon img{width:100%;height:100%;display:block}
.card h3{margin:0;font-size:1.1rem}.plat{color:var(--muted);font-size:.82rem}
.card p{margin:0;color:var(--muted);font-size:.95rem}
.soon{margin-top:auto;font-size:.8rem;color:var(--accent)}
.flag{grid-column:1/-1}
.principles{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:18px;padding:0 0 64px}
.principles div{border-top:2px solid var(--accent);padding-top:12px}.principles h4{margin:0 0 6px}.principles p{margin:0;color:var(--muted)}
.doc{max-width:760px;padding:48px 0 72px}.doc h2{margin-top:36px}.doc p,.doc li{color:var(--muted)}.doc strong{color:var(--text)}
footer{border-top:1px solid var(--line);padding:28px 0;color:var(--muted);font-size:.85rem;text-align:center}
"""


def page(title, body, desc, depth=0):
    up = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="stylesheet" href="{up}assets/site.css">
</head>
<body>
<div class="wrap">
<header>
  <a class="brand" href="{up}">Swift <span>App Studios</span></a>
  <nav><a href="{up}#apps">Apps</a><a href="{up}support/">Support</a><a href="{up}privacy/">Privacy</a></nav>
</header>
{body}
<footer>© 2026 CloudShifters · Swift App Studios · <a href="mailto:{SUPPORT}">{SUPPORT}</a> · <a href="{up}privacy/">Privacy Policy</a></footer>
</div>
</body>
</html>
"""


def icon(app, depth=0):
    path = ROOT / "assets" / "icons" / f"{app['key']}.png"
    if path.exists():
        return f'<img src="{"../" * depth}assets/icons/{app['key']}.png" alt="" width="256" height="256" loading="lazy">'
    return app["symbol"]


def card(app, depth=0):
    cls = "card flag" if app.get("flagship") else "card"
    return f"""<a class="{cls}" href="{"../" * depth}{app['key']}/">
  <div class="icon">{icon(app, depth)}</div>
  <div><h3>{html.escape(app['name'])}</h3><div class="plat">{app['platforms']}</div></div>
  <p>{html.escape(app['desc'])}</p>
  <div class="soon">Coming 2027 →</div>
</a>"""


def write(path, content):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content)


def main():
    write("assets/site.css", CSS.strip() + "\n")

    cards = "\n".join(card(a) for a in APPS)
    home = f"""
<section class="hero">
  <div class="badge">Native Swift · No subscription required · No tracking</div>
  <h1>Essential Apple apps.<br><em>Pay once. Own them.</em></h1>
  <p class="sub">A suite of fast, private apps for Mac, iPad and iPhone, built only with Apple's own frameworks.</p>
</section>
<section id="apps" class="grid">
{cards}
</section>
<section class="principles">
  <div><h4>Pay once</h4><p>Every app offers a one-time Pro unlock. No rent required for software that runs on your own device.</p></div>
  <div><h4>Private by design</h4><p>No accounts, no analytics, no servers of ours. Your data stays on your devices and your iCloud.</p></div>
  <div><h4>Truly native</h4><p>SwiftUI and Apple frameworks only. Small, fast and battery-friendly.</p></div>
  <div><h4>Your data stays yours</h4><p>If Pro ever lapses, nothing you made is deleted. It is kept safe and comes back when you upgrade again.</p></div>
</section>"""
    write("index.html", page("Swift App Studios — Native Apple apps you can own", home,
                             "Fast, private apps for Mac, iPad and iPhone. Pay once and own them."))

    for app in APPS:
        others = [a for a in APPS if a["key"] != app["key"] and a["category"] == app["category"]][:3]
        body = f"""
<section class="hero">
  <div class="icon" style="margin:0 auto;width:84px;height:84px;font-size:2.4rem;border-radius:20px">{icon(app, 1)}</div>
  <h1>{html.escape(app['name'])}</h1>
  <p class="sub"><strong>{html.escape(app['tagline'])}</strong><br>{html.escape(app['desc'])}</p>
  <p class="plat">{app['platforms']} · Free to try, with a Pro upgrade · Coming 2027</p>
</section>
<section class="doc" style="margin:0 auto;padding-top:0">
  <h2>Support</h2>
  <p>Questions or feedback? Email <a href="mailto:{SUPPORT}?subject={html.escape(app['name'])}">{SUPPORT}</a>. We reply within two business days.</p>
  <h2>Privacy</h2>
  <p>{html.escape(app['name'])} collects no personal data. See the <a href="../privacy/">Privacy Policy</a>.</p>
</section>
<section class="grid">{"".join(card(o, 1) for o in others)}</section>"""
        write(f"{app['key']}/index.html", page(f"{app['name']} — {app['tagline']}", body, app["desc"], depth=1))

    support = f"""
<section class="doc">
  <h1>Support</h1>
  <p>Email <a href="mailto:{SUPPORT}">{SUPPORT}</a> and include the app name, your device and its OS version. We reply within two business days.</p>
  <h2>Restoring a purchase</h2>
  <p>Open the app's Settings and choose <strong>Restore Purchases</strong> while signed in with the Apple Account you bought it with. Pro unlocks support Family Sharing.</p>
  <h2>Refunds</h2>
  <p>Apple handles App Store refunds. Request one at <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p>
</section>"""
    write("support/index.html", page("Support — Swift App Studios", support, "Get help with Swift App Studios apps.", depth=1))

    privacy = f"""
<section class="doc">
  <h1>Privacy Policy</h1>
  <p>Last updated: {UPDATED}</p>
  <p>This policy covers every app published by CloudShifters under the Swift App Studios name (the "apps") and this website.</p>
  <h2>1. We collect no personal data</h2>
  <p>The apps do not collect, store, transmit, sell or share personal data, usage analytics, crash telemetry, or your content (clipboard items, screen captures, audio, transcripts, documents, photos or notes) with us or with any third party. The apps contain no advertising or tracking SDKs. We run no servers that receive your data.</p>
  <h2>2. Processing happens on your device</h2>
  <p>Features such as text recognition, speech recognition, translation, image indexing and on-device AI use Apple frameworks on your device. Passwords, SSH keys and API keys are stored in the Apple Keychain on your device and, if you choose, in iCloud Keychain.</p>
  <h2>3. iCloud sync</h2>
  <p>Apps that offer sync store your data in <strong>your own</strong> iCloud account using Apple's CloudKit or iCloud Drive. We cannot access it. Apple's privacy policy governs iCloud.</p>
  <h2>4. Connections you initiate</h2>
  <p>Some apps connect only to destinations you choose: your own computers (screen sharing, SSH, camera monitoring) or AI providers whose API key you supply (for example Anthropic, OpenAI or Google) or a local model server. Content you send to an AI provider goes directly from your device to that provider under its terms and privacy policy, never through us.</p>
  <h2>5. Purchases</h2>
  <p>Apple processes all purchases. We receive no payment details, only anonymous sales reports from Apple.</p>
  <h2>6. Children</h2>
  <p>The apps are not directed at children under 13 and collect no data from anyone.</p>
  <h2>7. This website</h2>
  <p>This site uses no cookies, analytics or third-party scripts. GitHub Pages, our host, may keep standard server logs, which include IP addresses, for security.</p>
  <h2>8. Changes and contact</h2>
  <p>We will post any changes here and update the date above. Questions: <a href="mailto:{SUPPORT}">{SUPPORT}</a>. CloudShifters, publisher of Swift App Studios.</p>
</section>"""
    write("privacy/index.html", page("Privacy Policy — Swift App Studios", privacy, "Swift App Studios collects no personal data.", depth=1))

    # Retired apps: keep their URLs working by redirecting to the app that replaced them.
    for old, new in RETIRED.items():
        target = next(a for a in APPS if a["key"] == new)
        redirect = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved to {html.escape(target['name'])}</title>
<meta http-equiv="refresh" content="0; url=../{new}/">
<link rel="canonical" href="https://swiftappstudios.com/{new}/">
</head>
<body><p>This app is now part of <a href="../{new}/">{html.escape(target['name'])}</a>.</p></body>
</html>
"""
        write(f"{old}/index.html", redirect)

    write("CNAME", "swiftappstudios.com\n")
    write(".nojekyll", "")
    write("404.html", page("Not found — Swift App Studios", '<section class="hero"><h1>Page not found</h1><p class="sub"><a href="/">Back to all apps</a></p></section>', "Not found"))


if __name__ == "__main__":
    main()
