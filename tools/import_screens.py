#!/usr/bin/env python3
"""Copy the App Store preview cards from the SwiftApps repo into the site.

    python3 tools/import_screens.py <path-to-SwiftApps-checkout>

For every app in tools/apps.json, reads Apps/<Name>/AppStore/screenshots/cards.json and
its rendered cards/*.png, writes web-sized WebP copies to assets/screens/<key>/ and
records them in tools/screens.json (file, size, alt text). Re-run it whenever cards
change, then run tools/build.py. Needs Pillow.
"""
import json
import pathlib
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
LONG_EDGE = 1600  # cards are 2880x1800 (Mac) or 2064x2752 (iPad); this keeps them sharp on retina
ORDER = {"mac": 0, "ipad": 1, "iphone": 2}


def main(repo: pathlib.Path) -> None:
    apps = json.loads((ROOT / "tools" / "apps.json").read_text())
    manifest = {}
    for app in apps:
        folder = repo / "Apps" / app["name"] / "AppStore" / "screenshots"
        cards_json = folder / "cards.json"
        if not cards_json.exists():
            continue
        cards = [c for c in json.loads(cards_json.read_text()) if (folder / "cards" / c["out"]).exists()]
        cards.sort(key=lambda c: (ORDER.get(c["device"], 9), c["out"]))
        if not cards:
            continue
        out_dir = ROOT / "assets" / "screens" / app["key"]
        out_dir.mkdir(parents=True, exist_ok=True)
        for old in out_dir.glob("*.webp"):
            old.unlink()
        entries = []
        for c in cards:
            img = Image.open(folder / "cards" / c["out"]).convert("RGB")
            scale = LONG_EDGE / max(img.size)
            if scale < 1:
                img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
            name = pathlib.Path(c["out"]).stem + ".webp"
            img.save(out_dir / name, "WEBP", quality=82, method=6)
            alt = f"{c['headline']} {c['highlight']} {c['subhead']}".strip()
            entries.append({"file": name, "width": img.width, "height": img.height,
                            "device": c["device"], "alt": alt})
        manifest[app["key"]] = entries
    (ROOT / "tools" / "screens.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")
    print({k: len(v) for k, v in manifest.items()})


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(pathlib.Path(sys.argv[1]).resolve())
