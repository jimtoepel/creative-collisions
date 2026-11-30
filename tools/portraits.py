#!/usr/bin/env python3
"""Find a freely licensed portrait for each seat, with credit.

Usage:
  (Pin an exact Commons file with a '**Portrait file:**' line in the seat file.)
  python3 tools/portraits.py                  # starter council -> portraits/
  python3 tools/portraits.py --cast my-council # your cast -> my-council/portraits/
  python3 tools/portraits.py --only hermes     # one seat
  python3 tools/portraits.py --allow-attribution  # also accept CC BY / CC BY-SA (credited)

Rules this script keeps:
  * Sources: the character's Wikipedia lead image, then a Wikimedia Commons file search.
  * License gate: public domain or CC0 by default. CC BY / BY-SA only with
    --allow-attribution, and the credit is always written down.
  * Skips any file Commons marks with personality rights (photos of real people).
  * Never fetches film or TV stills: those are copyrighted, so they fail the gate.
    Seats without an image get a generated sigil card instead.
  * Identifies itself and waits between requests (Wikimedia API etiquette).

No dependencies beyond the Python 3 standard library.
"""
import argparse, json, os, re, sys, time, urllib.parse, urllib.request

UA = "creative-collisions/0.2 (https://github.com/jimtoepel/creative-collisions; portrait fetcher)"
PAUSE = 1.0  # seconds between API calls
WIDTH = 640

FREE = re.compile(r"(public domain|^pd\b|^pd-|cc0|cc-zero)", re.I)
ATTRIB = re.compile(r"^cc[ -]by(-sa)?\b", re.I)


def get_json(url):
    time.sleep(PAUSE)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def strip_html(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()


def file_info(filename):
    """Commons metadata + a resized URL for one File: title."""
    q = urllib.parse.urlencode({
        "action": "query", "format": "json", "prop": "imageinfo",
        "iiprop": "url|extmetadata|mime", "iiurlwidth": WIDTH,
        "titles": "File:" + filename.removeprefix("File:"),
    })
    pages = get_json("https://commons.wikimedia.org/w/api.php?" + q)["query"]["pages"]
    page = next(iter(pages.values()))
    if "imageinfo" not in page:
        return None
    ii = page["imageinfo"][0]
    md = ii.get("extmetadata", {})
    v = lambda k: strip_html(md.get(k, {}).get("value", ""))
    return {
        "file": page["title"],
        "mime": ii.get("mime", ""),
        "thumb": ii.get("thumburl") or ii.get("url"),
        "page": ii.get("descriptionurl", ""),
        "license": v("LicenseShortName"),
        "license_url": v("LicenseUrl"),
        "artist": v("Artist") or "Unknown",
        "title": clean_title(v("ObjectName") or page["title"].removeprefix("File:")),
        "restrictions": v("Restrictions"),
    }


def clean_title(t):
    """Commons titles sometimes carry Wikidata clutter ('title QS:P1476,...')."""
    t = re.split(r"\s*(?:title\s*)?QS:", t)[0]
    t = re.sub(r"^[A-Z][a-z]+:\s*", "", t)  # 'Spanish: Mercurio'
    return re.sub(r"\.(jpe?g|png|tiff?)$", "", t, flags=re.I).strip(" .") or "Untitled"


def passes(info, allow_attrib):
    if not info or not info["mime"].startswith("image/") or info["mime"] == "image/svg+xml":
        return False
    if info["restrictions"]:  # e.g. personality rights
        return False
    lic = info["license"]
    return bool(FREE.search(lic) or (allow_attrib and ATTRIB.search(lic)))


def candidates(wiki_title, search_terms, pin=None):
    """Yield Commons filenames: a pinned file, the Wikipedia lead image, then search hits."""
    if pin:
        yield pin
    try:
        s = get_json("https://en.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(wiki_title))
        src = (s.get("originalimage") or {}).get("source")
        if src:
            yield urllib.parse.unquote(src.rsplit("/", 1)[-1])
    except Exception as e:
        print(f"    wikipedia: {e}", file=sys.stderr)
    for term in search_terms:
        q = urllib.parse.urlencode({
            "action": "query", "format": "json", "list": "search",
            "srsearch": term + " filetype:bitmap", "srnamespace": 6, "srlimit": 8,
        })
        try:
            for hit in get_json("https://commons.wikimedia.org/w/api.php?" + q)["query"]["search"]:
                yield hit["title"]
        except Exception as e:
            print(f"    commons search: {e}", file=sys.stderr)


def seat_meta(path):
    """Read name, Wikipedia title and search terms from a seat file."""
    text = open(path, encoding="utf-8").read()
    name = re.search(r"^#\s+(.+)$", text, re.M).group(1).strip()
    wiki = re.search(r"^\*\*Wikipedia:\*\*\s*(.+)$", text, re.M)
    search = re.search(r"^\*\*Portrait search:\*\*\s*(.+)$", text, re.M)
    pin = re.search(r"^\*\*Portrait file:\*\*\s*(.+)$", text, re.M)
    base = name.removeprefix("The ").strip()
    return {
        "name": name,
        "wiki": wiki.group(1).strip() if wiki else base,
        "search": [t.strip() for t in search.group(1).split(";")] if search else [f"{base} painting", f"{base} vase"],
        "pin": pin.group(1).strip() if pin else None,
    }


def download(url, dest):
    time.sleep(PAUSE)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        f.write(r.read())


def write_credits(out_dir, manifest):
    lines = ["# Portrait credits", "",
             "Every image here passed a license check (public domain or CC0 unless noted) and links to its source.", ""]
    for slug, m in sorted(manifest.items()):
        lines.append(f"- **{m['seat']}**: *{m['title']}*, {m['artist']}. {m['license']}. [Source]({m['page']})")
    open(os.path.join(out_dir, "CREDITS.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cast", default="council", help="folder of seat files (default: council)")
    ap.add_argument("--only", help="slug of a single seat, e.g. hermes")
    ap.add_argument("--allow-attribution", action="store_true", help="also accept CC BY / CC BY-SA")
    ap.add_argument("--refresh", action="store_true", help="replace portraits that already exist")
    args = ap.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cast_dir = os.path.join(root, args.cast)
    out_dir = os.path.join(root, "portraits") if args.cast == "council" else os.path.join(cast_dir, "portraits")
    os.makedirs(out_dir, exist_ok=True)
    mpath = os.path.join(out_dir, "manifest.json")
    manifest = json.load(open(mpath)) if os.path.exists(mpath) else {}

    for fn in sorted(os.listdir(cast_dir)):
        if not fn.endswith(".md"):
            continue
        slug = fn[:-3]
        if args.only and slug != args.only:
            continue
        if slug in manifest and not args.refresh:
            print(f"  {slug}: kept ({manifest[slug]['license']})")
            continue
        meta = seat_meta(os.path.join(cast_dir, fn))
        print(f"  {slug}: looking…")
        found = None
        seen = set()
        for cand in candidates(meta["wiki"], meta["search"], meta["pin"]):
            if cand in seen:
                continue
            seen.add(cand)
            try:
                info = file_info(cand)
            except Exception as e:
                print(f"    {cand}: {e}", file=sys.stderr)
                continue
            if passes(info, args.allow_attribution):
                found = info
                break
            if len(seen) >= 12:
                break
        if not found:
            print(f"  {slug}: no freely licensed image, so the card gets a sigil")
            continue
        ext = ".png" if "png" in found["mime"] else ".jpg"
        dest = os.path.join(out_dir, slug + ext)
        download(found["thumb"], dest)
        manifest[slug] = {"seat": meta["name"], "img": slug + ext, **{k: found[k] for k in ("title", "artist", "license", "license_url", "page")}}
        print(f"  {slug}: {found['title'][:60]} ({found['license']})")
        json.dump(manifest, open(mpath, "w"), indent=2)

    json.dump(manifest, open(mpath, "w"), indent=2)
    write_credits(out_dir, manifest)
    print(f"done: {len(manifest)} portraits in {os.path.relpath(out_dir, root)}/ (credits in CREDITS.md)")


if __name__ == "__main__":
    main()
