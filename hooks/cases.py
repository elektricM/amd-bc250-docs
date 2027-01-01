"""Build the cards and filters of the cases page from docs/community/cases-data.json.

MkDocs runs this at build time and puts the result where cases.md has the line
<!-- cases -->. A new case is one entry in the data file, nothing else.

A filter shows up by itself once half of the cases state its value. The filters
in ALWAYS are there from the start. The parts shared with other pages are in filters.py.
"""
import datetime
import hashlib
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

import filters
from filters import link, tag

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs/community/cases-data.json"
PICTURES = ROOT / "docs/assets/cases"
SMALL = 320  # width of the small copy of a picture, in px
ENOUGH = 0.5
ALWAYS = {"psu", "cooler", "bed", "fan", "price", "type"}
MARKER = "<!-- cases -->"

PSU = {
    "flexatx": "FlexATX", "atx": "Full ATX", "sfx": "SFX", "tfx": "TFX", "lop": "LOP (Mean Well)",
    "lrs": "LRS, UHP (Mean Well)", "server": "Server", "led": "12 V LED supply", "ps3": "PS3",
    "external": "External or in a PC case", "other": "Other",
}
PSU_TOKEN = {"hp-server": "server", "server-1f": "server", "led-driver": "led"}
COOLING = {"stock": "Stock heatsink", "cpu-cooler": "CPU air cooler", "liquid": "Liquid (AIO)"}
FINS = {"uncut": "Uncut", "opened": "Opened", "either": "Uncut or opened"}
KIND = {"case": "Case", "open-frame": "Open frame", "mount": "Mount", "part": "Mod or part"}
PRICE = {"free": "Free", "paid": "Paid", "discord": "On Discord", "none": "No files"}
STATE = {"wip": "In progress", "request": "On request"}
MADE_OF = {
    "printed": "3D printed", "sheet-metal": "Sheet metal", "aluminium-profile": "Aluminium profile",
    "wood": "Wood", "acrylic": "Acrylic", "other": "Other",
}
FEATURES = {
    "front-usb": "Front USB", "power-button": "Power button", "display": "Display", "ssd": "SSD", "hdd": "HDD",
    "wifi": "Wi-Fi", "handle": "Handle", "dust-filter": "Dust filter", "lights": "Lights", "vesa": "VESA",
    "rack": "Rack", "backplate-cooling": "Backplate cooling", "toolless": "Toolless",
    "wall-mount": "Wall mount", "feet": "Feet", "sound-damping": "Sound damping", "controller-dock": "Controller dock",
}
SITES = {
    "printables": "Printables", "makerworld": "MakerWorld", "thingiverse": "Thingiverse", "github": "GitHub",
    "cults3d": "Cults3D", "thangs": "Thangs", "creality": "Creality Cloud", "myminifactory": "MyMiniFactory",
    "grabcad": "GrabCAD", "onshape": "Onshape", "gitlab": "GitLab", "ebay": "eBay", "etsy": "Etsy",
    "aliexpress": "AliExpress", "shop": "Shop", "website": "Website", "gdrive": "Google Drive", "youtube": "YouTube",
    "reddit": "Reddit", "discord": "Discord",
}
PICTURE_HOSTS = {"printables": "printables", "bblmw": "makerworld", "thingiverse": "thingiverse", "cults3d": "cults3d", "redd.it": "reddit", "github": "github"}
FILE_SITES = ("printables", "makerworld", "thingiverse", "github", "thangs", "creality", "gitlab", "gdrive")


# ── Values ──────────────────────────────────────────────────────────────────

def picture_name(case, url):
    """File name without ending. It changes with the address, so an old copy is never shown."""
    return f"{case['id']}-{hashlib.sha256(url.encode()).hexdigest()[:8]}"


def pictures_of(case):
    """Addresses of the pictures to show, the main one first. None when the maker forbids copies."""
    if case.get("copy_pictures") is False:
        return []
    return [url for url in [case.get("thumbnail"), *case.get("pictures", [])] if url]


def copy_of(case, url):
    """Name of the local copy, or None when there is none."""
    name = picture_name(case, url)
    return name if url in pictures_of(case) and (PICTURES / f"{name}.webp").exists() else None


def price_of(case):
    state = case["availability"]
    if state == "commercial":
        return "paid"
    if state == "public" or state == "wip" and any(site in case["links"] for site in FILE_SITES):
        return "free"
    return "discord" if state == "discord" else "none"


def volume_of(case):
    """Litres, and whether they are worked out from the outside size."""
    if "volume_l" in case:
        return case["volume_l"], False
    if "size_mm" in case:
        a, b, c = case["size_mm"]
        return a * b * c / 1e6, True
    return None, False


def fan_sizes(case):
    if "fan_mm" in case:
        return case["fan_mm"]
    # "120 x 32 mm" is a size and a thickness: keep only the size
    text = re.sub(r"(\d{2,3}) [x×] \d{2,3}(?= mm)", r"\1", case.get("fans", ""))
    text = re.sub(r", \d+ mm thick", "", text)
    return [int(size) for size in re.findall(r"\d{2,3}(?=[^+]*mm)", text)]


def psu_tokens(case):
    families = [case["psu_family"], *case.get("psu_also", [])]
    tokens = [PSU_TOKEN.get(family, family) for family in families]
    if "other" in tokens and (len(tokens) > 1 or not case["psu_label"]):
        tokens.remove("other")  # "other" without a label means: not stated
    if "lop" in tokens:
        named = " ".join([case["psu_label"], *case.get("psu_models", [])])
        models = re.findall(r"LOP-?(\d{3})", named) + re.findall(r"(?<=\d)/(\d{3})(?=[/ -]|$)", named)
        tokens += [f"lop-{model}" for model in models] or ["lop-?"]
    return list(dict.fromkeys(tokens))


def filament_kinds(case):
    return list(dict.fromkeys(re.split(r"[\s+-]", name)[0].upper() for name in case.get("filament", [])))


def yes_no(case, field):
    return [] if field not in case else ["yes" if case[field] else "no"]


# key: label, values of a case ([] = not stated), options (None = taken from the data), how to compare
FILTERS = {
    "psu": ("Power supply", psu_tokens, None, "is"),
    "cooler": ("Cooler", lambda c: c.get("cooling", []), COOLING, "is"),
    "bed": ("My printer", lambda c: [c["bed_mm"]] if "bed_mm" in c else [], {
        "180": "180 mm (A1 mini)", "220": "220 mm (Ender 3)", "256": "256 mm (A1, P1S, X1C)", "300": "300 mm", "350": "350 mm",
    }, "max"),
    "price": ("Price", lambda c: [price_of(c)], PRICE, "is"),
    "size": ("Volume", lambda c: [round(volume_of(c)[0], 1)] if volume_of(c)[0] else [], {
        "5": "Up to 5 L", "7": "Up to 7 L", "10": "Up to 10 L", "15": "Up to 15 L", "20": "Up to 20 L",
    }, "max"),
    "fan": ("Fan", fan_sizes, {"140": "140 mm", "120": "120 mm", "92": "92 mm", "80": "80 mm", "60": "60 mm", "40": "40 mm"}, "is"),
    "height": ("Cooler height", lambda c: [c["cooler_height_mm"]] if "cooler_height_mm" in c else [], {
        "47": "47 mm", "67": "67 mm", "120": "120 mm", "160": "160 mm",
    }, "min"),
    "fins": ("Heatsink fins", lambda c: {"either": ["uncut", "opened"]}.get(c.get("heatsink_fins"), [c[k] for k in ["heatsink_fins"] if k in c]),
             {"uncut": "Uncut", "opened": "Opened"}, "is"),
    "made": ("Made of", lambda c: c.get("made_of", []), MADE_OF, "is"),
    "filament": ("Filament", filament_kinds, None, "is"),
    "supports": ("Print supports", lambda c: yes_no(c, "supports"), {"no": "None", "yes": "Needed"}, "is"),
    "has": ("Has", lambda c: c.get("features", []), FEATURES, "is"),
    "tested": ("Tested by the maker", lambda c: yes_no(c, "tested"), {"yes": "Yes", "no": "No"}, "is"),
    "type": ("Type", lambda c: [c.get("kind", "case")], KIND, "is"),
}


def options_of(key, values):
    """Only options that some case has."""
    used = [str(value) for case_values in values for value in case_values]
    if key == "psu":
        options = {}
        for token, label in PSU.items():
            options[token] = label
            if token == "lop":
                options.update({model: f"LOP-{model[4:]} (Mean Well)" for model in sorted(set(used)) if re.fullmatch(r"lop-\d+", model)})
        return {token: label for token, label in options.items() if token in used}
    if key == "filament":
        return {name: name for name in sorted(set(used), key=lambda name: (-used.count(name), name)) if used.count(name) > 1}
    _, _, options, compare = FILTERS[key]
    return options if compare != "is" else {token: text for token, text in options.items() if token in used}


# ── HTML ────────────────────────────────────────────────────────────────────

def day(iso):
    date = datetime.date.fromisoformat(iso)
    return f"{date.day} {date:%b %Y}"


def number(value):
    return f"{value:g}"


def sizes(values):
    return " × ".join(number(value) for value in values) + " mm"


def site_links(case):
    return [(site, name, case["links"][site]) for site, name in SITES.items()
            if case["links"].get(site, "").startswith("https://")]


def field_name(field):
    return re.sub(r"_(mm|l|g)$", "", field).replace("_", " ")


def psu_text(case):
    families = [PSU[token] for token in psu_tokens(case) if token in PSU]
    label = case["psu_label"]
    if label and not case.get("psu_also"):
        return label
    return ", ".join(families) or label


def downloads_of(case):
    counts = [stats["downloads"] for site, stats in case.get("stats", {}).items() if site != "date" and "downloads" in stats]
    return sum(counts) if counts else None


def likes_of(case):
    counts = [stats["likes"] for site, stats in case.get("stats", {}).items() if site != "date" and "likes" in stats]
    return sum(counts) if counts else None


def stars_of(case):
    return case.get("stats", {}).get("github", {}).get("stars")


def counters(case):
    stats, rows = case.get("stats", {}), []
    for site in SITES:
        if site in stats:
            shown = [f"{value:,} {key if value != 1 or key == 'rating' else key[:-1]}" for key, value in stats[site].items() if key != "date"]
            rows.append(f"{SITES[site]}: {', '.join(shown)}" + (f" ({day(stats[site]['date'])})" if "date" in stats[site] else ""))
    return rows + [day(stats["date"])] if rows else []


def volume_text(case):
    litres, worked_out = volume_of(case)
    return "" if litres is None else f"{'≈ ' if worked_out else ''}{number(round(litres, 1))} L"


def facts(case):
    """Everything known, for the detail view. The first five are always there."""
    price = case.get("price")
    rows = [
        ("Power supply", psu_text(case)),
        ("Cooler", " or ".join(COOLING[kind] for kind in case.get("cooling", []))),
        ("Printer bed", f"{case['bed_mm']} mm or larger" if "bed_mm" in case else ""),
        ("Volume", volume_text(case)),
        ("Fans", case.get("fans") or ", ".join(f"{size} mm" for size in case.get("fan_mm", []))),
    ]
    rows = [(name, escape(value) or '<span class="case-unknown">Not stated</span>') for name, value in rows]
    more = [
        ("Size", sizes(case["size_mm"]) if "size_mm" in case else ""),
        ("Supply models", ", ".join(case.get("psu_models", []))),
        ("Largest supply", sizes(case["psu_max_mm"]) if "psu_max_mm" in case else ""),
        ("Cooler models", ", ".join(case.get("coolers", []))),
        ("Cooler height", f"Up to {case['cooler_height_mm']} mm" if "cooler_height_mm" in case else ""),
        ("Radiator", ", ".join(f"{size} mm" for size in case.get("radiator_mm", []))),
        ("Heatsink fins", FINS.get(case.get("heatsink_fins"), "")),
        ("Made of", ", ".join(MADE_OF[kind] for kind in case.get("made_of", []))),
        ("Print volume", sizes(case["print_mm"]) if "print_mm" in case else ""),
        ("Parts", str(case.get("parts", ""))),
        ("Largest part", sizes(case["largest_part_mm"]) if "largest_part_mm" in case else ""),
        ("Filament", ", ".join(case.get("filament", [])) + (f", {case['filament_g']} g" if "filament_g" in case else "")),
        ("Print time", f"{number(case['print_hours'])} h" if "print_hours" in case else ""),
        ("Print supports", {True: "Needed", False: "None"}.get(case.get("supports"), "")),
        ("Boards", str(case.get("boards", ""))),
        ("Hardware", ", ".join(case.get("hardware", []))),
        ("Drives", ", ".join(case.get("drives", []))),
        ("Has", ", ".join(FEATURES[name] for name in case.get("features", []))),
        ("Ports", ", ".join(case.get("ports", []))),
        ("Price", f"{number(price['amount'])} {price['currency']}" + (f" ({day(price['date'])})" if "date" in price else "") if price else ""),
        ("Tested by the maker", {True: "Yes", False: "No"}.get(case.get("tested"), "")),
        ("Tested by", case.get("tested_by", "")),
        ("Files", ", ".join(case.get("file_types", [])).upper()),
        ("Published", day(case["published"]) if "published" in case else ""),
        ("Updated", day(case["updated"]) if "updated" in case else ""),
        ("Licence", case.get("licence", "")),
    ]
    rows += [(name, escape(value.lstrip(", "))) for name, value in more if value]
    if case.get("remix_of"):
        rows.append(("Based on", ", ".join(link(one["url"], one["name"]) if "url" in one else escape(one["name"]) for one in case["remix_of"])))
    if counters(case):
        rows.append(("Numbers", "<br>".join(map(escape, counters(case)))))
    if case.get("sources"):
        by_page = {}
        for field, url in case["sources"].items():
            by_page.setdefault(url, []).append(field_name(field))
        rows.append(("Sources", "<br>".join(f"{link(url, urlsplit(url).netloc)} ({escape(', '.join(names))})"
                                            for url, names in by_page.items() if url.startswith("https://"))))
    for name, field in (("Measured from the files", "measured"), ("Read from a picture", "from_photo")):
        if case.get(field):
            rows.append((name, escape(", ".join(map(field_name, case[field])))))
    if case.get("notes"):
        rows.append(("Notes", "<br>".join(map(escape, case["notes"]))))
    if "checked" in case:
        rows.append(("Checked", day(case["checked"])))
    return rows


def photo(case, base):
    url = case.get("thumbnail")
    name = url and copy_of(case, url)
    if not name:
        return tag("div", class_="case-photo case-photo-none")
    small, large = f"{base}{name}-{SMALL}.webp", f"{base}{name}.webp"
    image = (f'<img src="{small}" srcset="{small} {SMALL}w, {large} 640w" sizes="(max-width: 44.99em) 5.5rem, 15rem"'
             f' alt="{escape(case["name"])}" loading="lazy" decoding="async" width="320" height="240">')
    return tag("div", image, class_="case-photo")


def credit(case):
    """Maker and the page the picture comes from."""
    host = urlsplit(case.get("thumbnail") or "").netloc
    if not host or not copy_of(case, case["thumbnail"]):
        return ""
    pages = {site: link(url, name) for site, name, url in site_links(case)}
    source = next((pages[site] for part, site in PICTURE_HOSTS.items() if part in host and site in pages), next(iter(pages.values()), ""))
    return tag("p", "Picture: " + ", ".join(filter(None, [escape(case["author"] or ""), source])), class_="case-credit")


def more_photos(case, base):
    names = [copy_of(case, url) for url in case.get("pictures", [])]
    return "".join(f'<img src="{base}{name}.webp" alt="" loading="lazy" decoding="async">'
                   for name in names if name)


def card(case, base, keys):
    price, downloads, stars = price_of(case), downloads_of(case), stars_of(case)
    unknown = '<span class="case-unknown" role="img" title="Not stated" aria-label="Not stated">?</span>'
    everything = facts(case)
    rows = dict(everything[:5])
    if "bed_mm" in case:
        rows["Printer bed"] = f"{case['bed_mm']} mm"
    short = "".join(tag("dt", label) + tag("dd", unknown if "case-unknown" in rows[name] else rows[name])
                    for label, name in (("Supply", "Power supply"), ("Cooler", "Cooler"), ("Printer", "Printer bed"), ("Volume", "Volume"), ("Fans", "Fans"))
                    if name != "Volume" or "size" in keys or "case-unknown" not in rows[name])
    badges = tag("span", PRICE[price], class_=f"case-tag case-tag-{price}")
    badges += "".join(tag("span", text, class_="case-tag") for text in (STATE.get(case["availability"]), KIND[case["kind"]] if case.get("kind", "case") != "case" else None) if text)
    if downloads is not None:
        badges += tag("span", f"↓ {downloads:,}", class_="case-count", role="img", title="Downloads", aria_label=f"{downloads:,} downloads")
    elif stars is not None:
        badges += tag("span", f"★ {stars:,}", class_="case-count", role="img", title="GitHub stars", aria_label=f"{stars:,} GitHub stars")
    links = "".join(link(url, name, aria_label=f"{case['name']} on {name}") for _, name, url in site_links(case))
    author = escape(case["author"] or "")
    if author and case.get("author_url", "").startswith("https://"):
        author = link(case["author_url"], case["author"])
    extra = more_photos(case, base)
    detail = tag("summary", "Details", aria_label=f"Details of {case['name']}")
    detail += tag("div", credit(case) + (tag("div", extra, class_="case-photos") if extra else "")
                  + tag("dl", "".join(tag("dt", name) + tag("dd", value) for name, value in everything), class_="case-facts")
                  + tag("p", escape(case["description"]), class_="case-text"), class_="case-detail")
    body = (tag("h2", tag("a", escape(case["name"]), href="#" + case["id"]), id=case["id"], class_="case-name")
            + (tag("p", author, class_="case-by") if author else "")
            + tag("dl", short, class_="case-specs") + tag("div", badges, class_="case-tags")
            + (tag("div", links, class_="case-links") if links else "") + tag("details", detail))
    return filters.item("li", photo(case, base) + tag("div", body, class_="case-body"),
                        {key: FILTERS[key][1](case) for key in keys},
                        {"new": case.get("published"), "name": case["name"], "size": volume_of(case)[0], "liked": likes_of(case)}, class_="case")


def popularity(case):
    downloads, stars = downloads_of(case), stars_of(case)
    return (0 if downloads is not None else 1 if stars is not None else 2, -(downloads or 0), -(stars or 0), case["name"].casefold())


def build(cases, base):
    values = {key: [read(case) for case in cases] for key, (_, read, _, _) in FILTERS.items()}
    keys = [key for key in FILTERS if key in ALWAYS or sum(map(bool, values[key])) >= ENOUGH * len(cases)]
    shown = {key: filters.Filter(FILTERS[key][0], options_of(key, values[key]), FILTERS[key][3]) for key in keys}
    sorts = {"liked": filters.Sort("Likes", "desc"), "new": filters.Sort("Newest", "desc"), "name": filters.Sort("Name")}
    if "size" in keys:
        sorts["size"] = filters.Sort("Smallest")
    here = Path(__file__).resolve().parent
    add = link("https://github.com/elektricM/amd-bc250-docs/issues/new?template=add-case.yml", "Add a case", class_="data-button")
    return "\n".join([
        f"<style>{(here / 'cases.css').read_text(encoding='utf-8')}</style>",
        filters.app("cases", shown, sorts, [card(case, base, keys) for case in sorted(cases, key=popularity)], "designs",
                    first_sort="Downloads", first=4, actions=add, item_class="cases"),
        '<dialog class="case-dialog md-typeset" id="case-dialog" aria-labelledby="case-dialog-name"></dialog>',
        f"<script>{(here / 'cases.js').read_text(encoding='utf-8')}</script>",
    ])


def on_page_content(html, page, config, files):
    if MARKER not in html:
        return html
    base = "../" * (page.url.rstrip("/").count("/") + 1) + "assets/cases/"
    return html.replace(MARKER, build(json.loads(DATA.read_text(encoding="utf-8")), base))
