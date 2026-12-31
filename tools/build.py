#!/usr/bin/env python3
"""Generates the static site from tools/apps.json. Run: python3 tools/build.py"""
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
APPS = json.loads((ROOT / "tools" / "apps.json").read_text())
# App Store preview cards per app key, written by tools/import_screens.py.
SCREENS_FILE = ROOT / "tools" / "screens.json"
SCREENS = json.loads(SCREENS_FILE.read_text()) if SCREENS_FILE.exists() else {}
# Which apps the home page gallery features, and how they are ranked (wave or revenue).
FEATURED = json.loads((ROOT / "tools" / "featured.json").read_text())
SUPPORT = "support@swiftappstudios.com"
UPDATED = "December 29, 2026"
# Retired app keys and the app that replaced each one.
RETIRED = {"ai": "core", "local": "core", "prompt": "core"}

CSS = """
:root{--bg:#0b0d12;--card:#141821;--line:#232838;--text:#eef1f7;--muted:#9aa3b5;--accent:#4f8cff;--accent2:#22d3ee}
@media (prefers-color-scheme: light){:root{--bg:#f6f7fb;--card:#fff;--line:#e3e6ee;--text:#11141b;--muted:#5b6475}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}body{overflow-x:clip}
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
.gallery{--slide-h:clamp(240px,46vw,520px);--dot:8px;--dot-bg:rgba(255,255,255,.36);--dot-hover:rgba(255,255,255,.5);--dot-on:rgba(255,255,255,.85);--chrome:rgba(255,255,255,.1);width:100vw;margin:8px calc(50% - 50vw) 40px;--progress:0}
@media (prefers-color-scheme: light){.gallery{--dot-bg:rgba(0,0,0,.36);--dot-hover:rgba(0,0,0,.5);--dot-on:rgba(0,0,0,.8);--chrome:rgba(0,0,0,.06)}}
.gallery-track{display:flex;gap:20px;overflow-x:auto;scroll-snap-type:x mandatory;padding:4px max(24px,calc(50% - 180px));scrollbar-width:none;list-style:none;margin:0}
.gallery-track::-webkit-scrollbar{display:none}
.gallery-slide{flex:0 0 auto;scroll-snap-align:center;height:var(--slide-h)}
.gallery-slide img{display:block;height:100%;width:auto;border-radius:18px;border:1px solid var(--line);background:var(--card)}
.gallery.ready .gallery-slide{opacity:.45;transform:scale(.97);transition:opacity .5s,transform .5s}
.gallery.ready .gallery-slide.current{opacity:1;transform:none}
.gallery-controls{display:flex;justify-content:center;align-items:center;gap:12px;margin-top:18px}
.gallery.single .gallery-controls{display:none}
.gallery:not(.ready) .gallery-toggle{display:none}
.gallery-dots{display:flex;align-items:center;gap:10px;margin:0;padding:12px 16px;border-radius:99px;background:var(--chrome);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);list-style:none}
.gallery-dot{display:block;position:relative;width:var(--dot);height:var(--dot);border-radius:99px;background:var(--dot-bg);overflow:hidden;transition:width .35s ease,background .2s}
.gallery-dot:hover{background:var(--dot-hover)}
.gallery-dot:focus-visible,.gallery-toggle:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.gallery-dot.current{width:36px;background:var(--dot-bg)}
.gallery-dot.current::after{content:"";position:absolute;inset:0;border-radius:inherit;background:var(--dot-on);transform-origin:left;transform:scaleX(var(--progress))}
.gallery.paused .gallery-dot.current::after,.gallery:not(.ready) .gallery-dot.current::after{transform:none}
.gallery-toggle{width:44px;height:44px;border-radius:50%;border:0;padding:0;display:grid;place-items:center;cursor:pointer;color:var(--text);background:var(--chrome);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)}
.gallery-toggle:hover{filter:brightness(1.25)}
.gallery-toggle svg{width:18px;height:18px;fill:currentColor}
.gallery-toggle .i-play,.gallery.paused .gallery-toggle .i-pause{display:none}
.gallery.paused .gallery-toggle .i-play{display:block}
.gallery-slide.feature{aspect-ratio:16/10}
.feature-link{display:block;height:100%;border-radius:18px;overflow:hidden;color:var(--text)}
.feature-link:hover{text-decoration:none}
.feature-link img{width:100%;height:100%;object-fit:cover}
.feature-tile{height:100%;display:flex;flex-direction:column;justify-content:flex-end;gap:10px;padding:clamp(20px,4vw,44px);border:1px solid var(--line);border-radius:18px;background:radial-gradient(120% 90% at 85% 10%,rgba(79,140,255,.35),transparent 60%),radial-gradient(90% 80% at 10% 100%,rgba(34,211,238,.18),transparent 60%),var(--card)}
.feature-tile .icon{width:clamp(64px,9vw,104px);height:clamp(64px,9vw,104px);border-radius:24%;margin-bottom:auto}
.feature-tile .eyebrow{color:var(--accent);font-size:.8rem;font-weight:600;letter-spacing:.06em;text-transform:uppercase}
.feature-tile h3{margin:0;font-size:clamp(1.5rem,3.4vw,2.6rem);letter-spacing:-.02em;line-height:1.1}
.feature-tile p{margin:0;color:var(--muted);max-width:560px;font-size:clamp(.9rem,1.5vw,1.05rem)}
.feature-tile .more{color:var(--accent);font-size:.95rem}
.gallery-track{align-items:center}
@media (max-width:640px){.gallery-slide.feature{width:86vw;height:auto;aspect-ratio:auto}.gallery-slide.feature .feature-link img{height:auto}.feature-tile{min-height:var(--slide-h)}.feature-tile .long{display:none}.feature-tile .icon{margin-bottom:12px}}
.visually-hidden{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
@media (prefers-reduced-motion: reduce){.gallery-dot,.gallery.ready .gallery-slide{transition:none}}
"""


def page(title, body, desc, depth=0):
    up = "../" * depth
    SCRIPT = f'<script src="{up}assets/gallery.js" defer></script>\n'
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
<footer>© 2026 CloudShifters LLC · Swift App Studios · <a href="mailto:{SUPPORT}">{SUPPORT}</a> · <a href="{up}privacy/">Privacy Policy</a></footer>
</div>
{SCRIPT if 'data-gallery' in body else ''}</body>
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


def gallery_section(prefix, label, slides, count):
    """Shared gallery markup: the strip, status dots and the play/pause button."""
    dots = "".join(
        f'<li><a class="gallery-dot" href="#{prefix}-{n + 1}" role="tab" aria-controls="{prefix}-{n + 1}">'
        f'<span class="visually-hidden">Slide {n + 1}</span></a></li>'
        for n in range(count))
    return f"""
<section class="gallery" data-gallery aria-roledescription="carousel" aria-label="{label}">
  <ul class="gallery-track">{slides}</ul>
  <div class="gallery-controls">
    <ul class="gallery-dots" role="tablist" aria-label="Choose a slide">{dots}</ul>
    <button class="gallery-toggle" type="button" aria-label="Pause gallery">
      <svg class="i-pause" viewBox="0 0 20 20" aria-hidden="true"><rect x="4.5" y="3.5" width="4" height="13" rx="1.2"/><rect x="11.5" y="3.5" width="4" height="13" rx="1.2"/></svg>
      <svg class="i-play" viewBox="0 0 20 20" aria-hidden="true"><path d="M6 3.9v12.2c0 .8.9 1.3 1.6.9l9.6-6.1c.6-.4.6-1.3 0-1.7L7.6 3C6.9 2.6 6 3.1 6 3.9z"/></svg>
    </button>
  </div>
</section>"""


def gallery(app):
    """The App Store preview cards for one app page, or nothing if it has none yet."""
    shots = SCREENS.get(app["key"], [])
    if not shots:
        return ""
    name = html.escape(app["name"])
    slides = "".join(
        f'<li class="gallery-slide" id="{app["key"]}-shot-{n + 1}" role="group" aria-roledescription="slide" '
        f'aria-label="{n + 1} of {len(shots)}"><img src="../assets/screens/{app["key"]}/{s["file"]}" '
        f'width="{s["width"]}" height="{s["height"]}" alt="{html.escape(s["alt"])}"'
        f'{" loading=" + chr(34) + "lazy" + chr(34) if n else ""} decoding="async"></li>'
        for n, s in enumerate(shots))
    return gallery_section(f'{app["key"]}-shot', f"{name} screenshots", slides, len(shots))


def featured_apps():
    """Apps for the home page gallery, ranked as tools/featured.json says."""
    wave = {k: i for i, k in enumerate(FEATURED["wave"])}
    by_key = {a["key"]: a for a in APPS}
    keys = [k for k in FEATURED["wave"] if k in by_key]
    keys += [a["key"] for a in APPS if a["key"] not in wave]  # new apps not yet ranked go last
    if FEATURED.get("rank_by") == "revenue":
        revenue = FEATURED.get("revenue", {})
        keys.sort(key=lambda k: (-(revenue.get(k) or 0), wave.get(k, len(wave))))
    return [by_key[k] for k in keys[: FEATURED.get("limit", 7)]]


def feature_slide(app, n, total):
    """A home page slide: the app's landscape preview card if it has one, else a designed tile."""
    shot = next((s for s in SCREENS.get(app["key"], []) if s["width"] > s["height"]), None)
    label = f'{html.escape(app["name"])}: {html.escape(app["tagline"])}'
    if shot:
        inner = (f'<img src="assets/screens/{app["key"]}/{shot["file"]}" width="{shot["width"]}" height="{shot["height"]}" '
                 f'alt="{html.escape(shot["alt"])}"{" loading=" + chr(34) + "lazy" + chr(34) if n else ""} decoding="async">')
    else:
        inner = f"""<div class="feature-tile">
      <div class="icon">{icon(app)}</div>
      <div class="eyebrow">{html.escape(app['platforms'])}</div>
      <h3>{html.escape(app['name'])}</h3>
      <p><strong>{html.escape(app['tagline'])}.</strong> <span class="long">{html.escape(app['desc'])}</span></p>
      <span class="more">Learn more →</span>
    </div>"""
    return (f'<li class="gallery-slide feature" id="featured-{n + 1}" role="group" aria-roledescription="slide" '
            f'aria-label="{n + 1} of {total}"><a class="feature-link" href="{app["key"]}/" aria-label="{label}">{inner}</a></li>')


def write(path, content):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content)


def main():
    write("assets/site.css", CSS.strip() + "\n")

    cards = "\n".join(card(a) for a in APPS)
    feat = featured_apps()
    home = f"""
<section class="hero">
  <div class="badge">Native Swift · No subscription required · No tracking</div>
  <h1>Essential Apple apps.<br><em>Pay once. Own them.</em></h1>
  <p class="sub">A suite of fast, private apps for Mac, iPad and iPhone, built only with Apple's own frameworks.</p>
</section>
{gallery_section("featured", "Featured apps", "".join(feature_slide(a, n, len(feat)) for n, a in enumerate(feat)), len(feat))}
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
  <p class="plat">{app['platforms']} · {'Free, no in-app purchases' if app.get('free') else 'Free to try, with a Pro upgrade'} · Coming 2027</p>
</section>{gallery(app)}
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
  <p>This policy covers every app published by CloudShifters LLC under the Swift App Studios name (the "apps") and this website.</p>
  <h2>1. We collect no personal data</h2>
  <p>The apps do not collect, store, transmit, sell or share personal data, usage analytics, crash telemetry, or your content (clipboard items, screen captures, audio, transcripts, documents, photos or notes) with us or with any third party, except as you direct in section 4. The apps contain no advertising or tracking SDKs. We run no servers that receive your data.</p>
  <h2>2. Processing happens on your device</h2>
  <p>Features such as text recognition, speech recognition, translation, image indexing and on-device AI use Apple frameworks on your device. Passwords, SSH keys and API keys are stored in the Apple Keychain on your device and, if you choose, in iCloud Keychain.</p>
  <h2>3. iCloud sync</h2>
  <p>Apps that offer sync store your data in <strong>your own</strong> iCloud account using Apple's CloudKit or iCloud Drive. We cannot access it. Apple's privacy policy governs iCloud.</p>
  <h2>4. Connections you initiate</h2>
  <p>Some apps connect only to destinations you choose: your own computers (screen sharing, SSH, camera monitoring) or AI providers whose API key you supply (for example Anthropic, OpenAI or Google), Ollama (on your own server or Ollama's cloud) or a local model server. Before any content goes to an outside AI service, the app names the provider and asks for your permission, unless you have already turned that service on in the app's Settings; you can turn it off there at any time. Your prompts and content go directly from your device to the provider you choose, under your own account (and your own API key, where the provider uses one) and that provider's terms and privacy policy. They never pass through us, and we never receive, store or see them. Apple Intelligence features may use Apple's Private Cloud Compute, which Apple's own Apple Intelligence settings and privacy policy cover; the apps don't ask about it separately.</p>
  <p>SwiftMind's GitHub features use your GitHub token, which is stored only in the Keychain on that device, is not synced, and is sent only to GitHub (api.github.com). Pull request content is fetched to your device. Code goes only to the AI providers you pick, after you consent, or stays on your device. Posts go to GitHub only when you confirm.</p>
  <p>SwiftInk's optional Publish to GitHub Gist feature, part of SwiftInk Pro, uses your own GitHub personal access token, which is stored only in the Keychain on that device and is not synced. A note is sent only after you see what will be sent and confirm. It goes directly from your device to GitHub (api.github.com) as a secret gist, or a public one if you choose. It never passes through us, and we collect nothing. GitHub's privacy statement covers what you publish.</p>
  <h2>5. Purchases</h2>
  <p>Apple processes all purchases. We receive no payment details, only anonymous sales reports from Apple.</p>
  <h2>6. Children</h2>
  <p>The apps are not directed at children under 13 and collect no data from anyone.</p>
  <h2>7. This website</h2>
  <p>This site uses no cookies, analytics or third-party scripts. GitHub Pages, our host, may keep standard server logs, which include IP addresses, for security.</p>
  <h2>8. Changes and contact</h2>
  <p>We will post any changes here and update the date above. Questions: <a href="mailto:{SUPPORT}">{SUPPORT}</a>. CloudShifters LLC, publisher of Swift App Studios.</p>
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
