"""Complete a release's Pages site: the docs outputs, plus catalog.json and the redirects.

    python3 scripts/stage_site.py <site> --tag 2026.12.0 --commit <sha>

<site> holds the kibot-docs artifact that docs.yml built for the tagged commit: each
board's outputs and renders, and the outputs.json that lists them. This adds

- catalog.json: the tag, and each released item with its boards, for feastorg.github.io
  to build the item pages from;
- a page at the site's root, at each page the old site had under docs/, and at each item's
  folder, that redirects to the matching page on feastorg.github.io.

It refuses outputs built from another commit, a listed file that is missing, a released item
with no board, and a board of no released item.
"""

import argparse
import html
import json
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from catalog import load  # noqa: E402

HUB = "https://feastorg.github.io/projects/protokit/"
FIELDS = ["name", "kind", "summary", "status", "licence", "origin"]


def released(root: Path) -> list[dict]:
    """Each released item, as catalog.json holds it, without its boards."""
    items, errors = load(root)
    if errors:
        raise SystemExit("item.yaml errors; run `just check`:\n" + "\n".join(errors))
    return [{**{k: item[k] for k in FIELDS}, "path": d.relative_to(root).as_posix()}
            for d, item in items if item.get("release", True)]


def add_boards(items: list[dict], projects: list[dict]) -> list[str]:
    """Give each item its boards, by outputs.json's `path`. Returns what does not match."""
    for item in items:
        item["boards"] = [p["path"] for p in projects
                          if PurePosixPath(p["path"]).is_relative_to(item["path"])]
    known = {b for item in items for b in item["boards"]}
    return ([f"{item['path']}: no board in outputs.json" for item in items if not item["boards"]]
            + [f"{p['path']}: a board of no released item" for p in projects if p["path"] not in known])


def redirects(root: Path, items: list[dict]) -> dict[str, str]:
    """Each page to write, and the address it sends to."""
    pages = {"index.html": HUB}
    for md in sorted((root / "docs").rglob("*.md")):
        rel = md.relative_to(root / "docs")
        if rel.name in ("README.md", "index.md"):
            folder = "" if rel.parent == Path(".") else f"{rel.parent.as_posix()}/"
            pages[f"docs/{folder}index.html"] = HUB + folder
        else:
            page = rel.with_suffix("").as_posix()
            pages[f"docs/{page}.html"] = f"{HUB}{page}/"
    return pages | {f"{item['path']}/index.html": f"{HUB}{item['name']}/" for item in items}


def redirect_page(url: str) -> str:
    u = html.escape(url, quote=True)
    return ('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">\n'
            f'<title>Moved</title><link rel="canonical" href="{u}">\n'
            f'<meta http-equiv="refresh" content="0; url={u}">\n'
            f'</head><body><p>This page is now at <a href="{u}">{u}</a>.</p></body></html>\n')


def main(argv: list[str] | None = None, root: Path = Path(".")) -> int:
    ap = argparse.ArgumentParser(description="Complete a release's Pages site.")
    ap.add_argument("site", type=Path, help="the downloaded kibot-docs artifact")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--commit", required=True)
    args = ap.parse_args(argv)

    outputs = json.loads((args.site / "outputs.json").read_text())
    items = released(root)
    errors = add_boards(items, outputs["projects"])
    if outputs["commit"] != args.commit:
        errors.append(f"the outputs are of {outputs['commit']}, not {args.commit}")
    errors += [f"{f}: listed in outputs.json, and missing" for p in outputs["projects"]
               for f in p["outputs"] + p["renders"] if not (args.site / f).is_file()]
    if errors:
        raise SystemExit("\n".join(errors))

    (args.site / "catalog.json").write_text(json.dumps({"release": args.tag, "items": items}, indent=2) + "\n")
    pages = redirects(root, items)
    for page, url in pages.items():
        (args.site / page).parent.mkdir(parents=True, exist_ok=True)
        (args.site / page).write_text(redirect_page(url))
    print(f"{len(items)} items, {len(outputs['projects'])} boards, {len(pages)} redirects")
    return 0


if __name__ == "__main__":
    sys.exit(main())
