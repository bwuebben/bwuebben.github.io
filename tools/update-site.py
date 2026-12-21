#!/usr/bin/env python3
"""Refresh the shared favicon, navigation and styles in static pages."""

import argparse
import hashlib
import html
import json
import posixpath
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
NAV = re.compile(r"<!-- site:navigation -->.*?<!-- /site:navigation -->", re.S)
STYLES = re.compile(r"<!-- site:styles -->.*?<!-- /site:styles -->", re.S)
HEAD = re.compile(r"(<head\b[^>]*>)(.*?)(</head\s*>)", re.I | re.S)
LINK = re.compile(r'''<link\b(?:[^>"']|"[^"]*"|'[^']*')*>''', re.I)


def shared_favicon(source, favicon):
    """Keep one browser icon in the head, including in standalone explorers."""
    class IconLink(HTMLParser):
        is_icon = False

        def handle_starttag(self, tag, attrs):
            if tag == "link":
                self.is_icon = "icon" in (dict(attrs).get("rel") or "").lower().split()

    def head(match):
        installed = False

        def link(item):
            nonlocal installed
            parser = IconLink()
            parser.feed(item[0])
            if not parser.is_icon:
                return item[0]
            if installed:
                return ""
            installed = True
            return favicon

        content = LINK.sub(link, match[2])
        if not installed:
            content = content.rstrip() + "\n" + favicon + "\n"
        return match[1] + content + match[3]

    return HEAD.sub(head, source, count=1)


def paper_destinations():
    """Match external reading links to the catalogue, excluding unrelated citations."""
    targets = {}
    for paper in json.loads((ROOT / "data/papers.json").read_text())["papers"]:
        slug = paper["slug"]
        for record in [paper.get("archive"), *paper.get("archive_history", [])]:
            if record and record["name"] in {"arXiv", "SSRN", "Zenodo"}:
                targets[record["url"]] = [record["name"].lower() + "_click", slug]
        for resource in paper["resources"]:
            target = urlsplit(resource["url"])
            if target.hostname == "github.com" and target.path.lower().endswith(".pdf"):
                targets[resource["url"]] = ["github_pdf_click", slug]
    return targets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Report stale pages without writing.")
    args = parser.parse_args()
    config = json.loads((ROOT / "site.json").read_text())
    template = (ROOT / "templates/navigation.html").read_text().rstrip()
    favicon = (ROOT / "templates/favicon.html").read_text().strip()
    measurement_id = config.get("google_analytics_id", "")
    if measurement_id and not re.fullmatch(r"G-[A-Z0-9]+", measurement_id):
        raise ValueError("Expected a public GA4 web stream measurement ID")
    styles = ["assets/theme.css", "assets/style.css"]
    menu_script = "assets/navigation.js"
    analytics = "assets/analytics.js"
    destinations = paper_destinations() if measurement_id else {}
    versions = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()[:12]
                for name in [*styles, menu_script, analytics]}
    # theme.css declares --bg twice: the light value first, the dark one inside
    # the prefers-color-scheme block. Browsers tint their chrome to match.
    backgrounds = re.findall(r"--bg:\s*(#[0-9a-fA-F]{6})", (ROOT / "assets/theme.css").read_text())
    if len(backgrounds) != 2:
        raise ValueError("assets/theme.css: expected a light and a dark --bg value")
    theme_metas = "\n".join(
        f'<meta name="theme-color" content="{colour}" media="(prefers-color-scheme: {scheme})">'
        for colour, scheme in zip(backgrounds, ("light", "dark")))
    pending = []
    for page in sorted(ROOT.rglob("*.html")):
        relative = page.relative_to(ROOT).as_posix()
        if relative.split("/")[0] in {"tools", "templates", "content", "review", ".git"}:
            continue
        source = page.read_text()
        output = shared_favicon(source, favicon)
        if "<!-- site:navigation -->" not in source:
            if output != source:
                pending.append((page, output))
            continue
        if len(NAV.findall(source)) != 1 or len(STYLES.findall(source)) != 1:
            raise ValueError(f"{relative}: expected one navigation and one styles block")
        route = "/" + relative
        if route.endswith("index.html"):
            route = route[:-len("index.html")]
        parent = page.parent.relative_to(ROOT).as_posix()

        def local_url(url):
            target = url.lstrip("/") or "."
            result = posixpath.relpath(target, parent)
            return result.rstrip("/") + "/" if url.endswith("/") else result

        def render_link(item):
            target = ROOT / item["href"].lstrip("/")
            if item["href"].endswith("/"):
                target /= "index.html"
            if not target.is_file():
                raise ValueError(f"Navigation target does not exist: {item['href']}")
            current = ' aria-current="page"' if item["href"] == route else ""
            return (f'<a href="{html.escape(local_url(item["href"]), quote=True)}"'
                    f'{current}>{html.escape(item["label"])}</a>')

        links = []
        for item in config["navigation"]:
            if "children" in item:
                active = any(child["href"] == route or
                             (child["href"] != "/" and child["href"].endswith("/")
                              and route.startswith(child["href"]))
                             for child in item["children"])
                classes = "nav-group is-current" if active else "nav-group"
                if any(child.get("heading") for child in item["children"]):
                    classes += " has-sections"
                child_items = []
                for child in item["children"]:
                    if child.get("heading"):
                        child_items.append(
                            '            <li class="nav-submenu-heading" role="presentation">'
                            f'{html.escape(child["heading"])}</li>')
                    child_items.append(f'            <li>{render_link(child)}</li>')
                children = "\n".join(child_items)
                links.append(
                    f'      <li>\n'
                    f'        <details class="{classes}" name="site-menu">\n'
                    f'          <summary>{html.escape(item["label"])}</summary>\n'
                    f'          <ul class="nav-submenu">\n{children}\n          </ul>\n'
                    f'        </details>\n'
                    f'      </li>')
            else:
                links.append(f'      <li>{render_link(item)}</li>')
        navigation = template.replace("{{links}}", "\n".join(links))
        stylesheet_links = "\n".join(
            f'<link rel="stylesheet" href="{local_url("/" + name)}?v={versions[name]}">'
            for name in styles) + "\n" + theme_metas
        stylesheet_links += f'\n<script defer src="{local_url("/" + menu_script)}?v={versions[menu_script]}"></script>'
        if measurement_id:
            # Ignore the old lookup when rebuilding. Only include links on this page.
            content = STYLES.sub("", source)
            links = {url: info for url, info in destinations.items()
                     if url in content or html.escape(url) in content}
            lookup = html.escape(json.dumps(links, separators=(",", ":")))
            paper_links = f' data-paper-links="{lookup}"' if links else ""
            stylesheet_links += (
                f'\n<script defer src="{local_url("/" + analytics)}?v={versions[analytics]}"'
                f' data-measurement-id="{measurement_id}"{paper_links}></script>')
        output = NAV.sub(lambda _: f"<!-- site:navigation -->\n{navigation}\n<!-- /site:navigation -->", output)
        output = STYLES.sub(lambda _: f"<!-- site:styles -->\n{stylesheet_links}\n<!-- /site:styles -->", output)
        explorer_assets = {
            "numerical-count/index.html": ("style.css", "model.js", "app.js"),
            "at-the-wall/index.html": ("style.css", "model.js", "app.js"),
            "singularity-microscope/index.html": ("../assets/scale-explorers.css", "model.js", "app.js"),
            "geometry-particles/index.html": ("../assets/scale-explorers.css", "model.js", "app.js"),
            "when-walls-collide/index.html": ("style.css", "model.js", "app.js"),
            "cobordism-explorer/index.html": ("site.css", "math.js", "app.js"),
            "pillowcase-explorer/index.html": ("styles.css", "site.css", "model.js", "app.js"),
            "conifold-lab/index.html": ("styles.css", "model.js", "app.js"),
            "beyond-hrp-lab/index.html": ("site.css", "math.js", "app.js"),
            "gallery/index.html": ("style.css", "app.js"),
        }
        for name in explorer_assets.get(relative, ()):
            version = hashlib.sha256((page.parent / name).read_bytes()).hexdigest()[:12]
            output = re.sub(
                rf'((?:href|src)="){re.escape(name)}(?:\?v=[^"]*)?(")',
                lambda match: match[1] + name + "?v=" + version + match[2], output)
        if output != source:
            pending.append((page, output))
    for page, output in pending:
        print(f"{'Stale' if args.check else 'Updated'}: {page.relative_to(ROOT)}")
        if not args.check:
            page.write_text(output)
    if args.check and pending:
        raise SystemExit(1)
    if not pending:
        print("Shared favicon, navigation and styles are up to date.")


if __name__ == "__main__":
    main()
