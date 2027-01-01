"""Build the tables of docs/data/*.json at build time.

MkDocs puts the table of docs/data/<name>.json where a page has the line
<!-- data:<name> -->. A new row is one entry in the data file, nothing else.
The filters and sorting come from filters.py and work on every table the same way.
"""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

import filters
from filters import Filter, Sort, link, tag

DATA = Path(__file__).resolve().parent.parent / "docs/data"
MARKER = re.compile(r"<!-- data:([a-z-]+) -->")
STYLE = """
.md-content__inner { max-width: 72rem; }
.md-typeset .data-table table:not([class]) :is(th, td) { min-width: 4rem; padding: 0.4rem 0.5rem; vertical-align: top; }
.md-typeset .data-table table:not([class]) :is(th, td):first-child { min-width: 8rem; }
.md-typeset .data-table table:not([class]) .data-wide { min-width: 14rem; }
.md-typeset .data-table td p { margin: 0.25rem 0 0; }
.md-typeset .data-table td p:first-child { margin: 0; }
.md-typeset .data-table .data-hash { word-break: break-all; font-size: 0.55rem; }
.data-nowrap { white-space: nowrap; }
"""
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
SITES = {
    "www.meanwell.com": "Mean Well", "elektricm.github.io": "These docs", "bc250.info": "bc250.info", "github.com": "GitHub",
    "gitlab.com": "GitLab", "www.arctic.de": "Arctic", "www.kleinanzeigen.de": "Kleinanzeigen", "www.tp-link.com": "TP-Link",
}
REPOS = {"bc250-unofficial-community-guide": "Community guide", "bc250-documentation": "First board docs", "SteamMachine": "NexGen3D"}
GITHUB = re.compile(r"/([^/]+/[^/]+)(?:/(discussions)/(\d+))?")
CURRENCY = {"USD": "US$", "EUR": "€", "GBP": "£", "AUD": "AU$", "CAD": "CA$"}
PSU_TYPE = {"open-frame": "Open board", "enclosed": "Metal case, screw terminals", "desktop-adapter": "Closed brick", "flex-atx": "Flex ATX",
            "sfx": "SFX", "tfx": "TFX", "atx": "ATX", "server": "Server", "console": "From a console"}
RESULT = {"works": "Works", "shutdown": "Switches off", "failed": "Failed"}
COOLER_TYPE = {"stock": "Stock heatsink", "air": "Air cooler", "liquid": "Liquid cooler"}
ACCESSORY_TYPE = {"wifi-bt": "Wi-Fi and Bluetooth", "bluetooth": "Bluetooth", "video-adapter": "DisplayPort to HDMI", "mst-hub": "Two screens (MST)",
                  "storage": "Storage", "usb-hub": "USB hub", "audio": "Sound", "controller": "Controller", "power-control": "Power control"}
STATUS = {"works": "Works", "partial": "With limits", "fails": "Does not work"}
BIOS_KIND = {"stock": "Stock", "mod": "Modified"}
PRICE_KIND = {"asking": "Asked", "sold": "Sold", "mixed": "Asked and sold", "estimate": "Estimate"}


# ── Parts of a cell ─────────────────────────────────────────────────────────

def day(iso):
    parts = [int(part) for part in iso.split("-")]
    return " ".join([str(one) for one in parts[2:]] + [MONTHS[parts[1] - 1], str(parts[0])])


def source(one, label=None):
    url = urlsplit(one["url"])
    found = GITHUB.match(url.path) if url.netloc == "github.com" else None
    if label:
        name = label
    elif found:
        repo = found.group(1).split("/")[1]
        name = REPOS.get(repo, repo) + (f" #{found.group(3)}" if found.group(3) else "")
    else:
        name = SITES.get(url.netloc, url.netloc.removeprefix("www."))
    return link(one["url"], name) + (f", {day(one['date'])}" if "date" in one else f", read {day(one['read'])}")


def sources(row):
    return "<br>".join(source(one) for one in row.get("sources", []))


def text(value):
    return escape(str(value)) if value is not None else ""


def note(value):
    return tag("p", text(value)) if value else ""


def number(value):
    return f"{value:g}"


def size(values):
    return " × ".join(map(number, values)) + " mm" if values else ""


def money(low, high, currency):
    return CURRENCY[currency] + number(low) + (f" to {number(high)}" if high else "")


def first_number(value):
    return int(re.match(r"\d+", value).group())


# ── Tables. Each row: cells, filter values, sort values ─────────────────────

def psu_row(row):
    power = f"{number(row['rated_w'])} W" if "rated_w" in row else ""
    if "airflow_cfm" in row:
        power += f" with {number(row['airflow_cfm'])} CFM"
    if "no_airflow_w" in row:
        power += f"<br>{number(row['no_airflow_w'])} W without a fan"
    reports = "".join(tag("p", tag("strong", RESULT[one["result"]]) + ": " + text(one["text"]) + " " + source(one["source"])) for one in row.get("reports", []))
    prices = "<br>".join(("about " if one.get("approx") else "") + money(one["amount"], one.get("max"), one["currency"])
                         + (f" ({text(one['note'])})" if "note" in one else "") + "<br>" + source(one["source"]) for one in row.get("prices", []))
    sheets = [source(row["datasheet"], "Data sheet")] if "datasheet" in row else []
    cells = [tag("strong", text(row["name"])) + note(row.get("notes")), PSU_TYPE[row["type"]], power, f"{number(row['amps_12v'])} A" if "amps_12v" in row else "",
             size(row.get("size_mm")), text(row["connection"]), reports, prices, "<br>".join(sheets + ([sources(row)] if "sources" in row else []))]
    values = {"type": [row["type"]], "power": [row[key] for key in ["rated_w"] if key in row], "fanless": [row[key] for key in ["no_airflow_w"] if key in row]}
    return cells, values, {"name": row["name"], "power": row.get("rated_w"), "amps": row.get("amps_12v")}


def cooler_row(row):
    results = ""
    for one in row.get("results", []):
        setup = [f"{one['cu']} CU" if "cu" in one else "", f"GPU {number(one['gpu_mhz'])} MHz" if "gpu_mhz" in one else "", f"CPU {number(one['cpu_mhz'])} MHz" if "cpu_mhz" in one else "",
                 f"{number(one['power_w'])} W" if "power_w" in one else "", f"room {number(one['room_c'])} °C" if "room_c" in one else ""]
        results += tag("p", tag("strong", text(one["temp_c"]) + " °C") + ": " + "; ".join([text(one["load"])] + [part for part in setup if part]) + ". " + source(one["source"]))
    height = f"{number(row['height_mm'])} mm" + (f" ({text(row['height_note'])})" if "height_note" in row else "") if "height_mm" in row else ""
    radiator = f"{number(row['radiator_mm'])} mm radiator, " if "radiator_mm" in row else ""
    mount = link(row["mount"]["url"], row["mount"]["name"]) if "mount" in row else ""
    cells = [tag("strong", text(row["name"])) + note(row.get("notes")), COOLER_TYPE[row["type"]], mount, height, radiator + text(row.get("fans")), results, sources(row)]
    return cells, {"type": [row["type"]], "height": [row["height_mm"]] if "height_mm" in row else []}, {"name": row["name"], "height": row.get("height_mm")}


def accessory_row(row):
    details = [f"{label}: {text(row[key])}" for key, label in {"chip": "Chip", "standard": "Standard", "max_mode": "Picture", "sound": "Sound", "hdr": "HDR", "vrr": "VRR"}.items() if key in row]
    cells = [tag("strong", text(row["name"])), ACCESSORY_TYPE[row["type"]], STATUS[row["status"]], "<br>".join(details), text(row.get("text")), sources(row)]
    return cells, {"type": [row["type"]], "status": [row["status"]]}, {"name": row["name"], "type": ACCESSORY_TYPE[row["type"]]}


def bios_row(row):
    file = tag("code", text(row["file"])) if "file" in row else ""
    if "sha256" in row:
        file += tag("p", f"SHA256 {row['sha256']}", class_="data-hash") + tag("p", f"Checked {day(row['checked'])}")
    if "md5" in row:
        file += tag("p", f"MD5 {row['md5']}", class_="data-hash")
    cells = [tag("strong", text(row["name"])), BIOS_KIND[row["kind"]], text(row.get("changes")), text(row.get("problems")), file, text(row["origin"]), sources(row)]
    return cells, {"base": [slug(row["base"])], "kind": [row["kind"]]}, {"name": row["name"]}


def price_row(row):
    cells = [tag("span", day(row["date"]), class_="data-nowrap"), text(row["region"]), text(row["place"]), text(row["item"]).capitalize() if row["item"] != "complete PC" else "Complete PC",
             money(row["low"], row.get("high"), row["currency"]), PRICE_KIND[row["kind"]], text(row.get("note")), source(row["source"])]
    return cells, {"region": [slug(row["region"])], "what": [slug(row["item"])], "kind": [row["kind"]]}, {"date": row["date"], "region": row["region"]}


def fault_row(row):
    cells = [tag("strong", text(row["symptom"])), text(row["cause"]), text(row["fix"]), "One report" if row["evidence"] == "one" else "Several reports", sources(row)]
    return cells, {"evidence": [row["evidence"]]}, {}


def slug(value):
    return value.lower().replace(" ", "-")


def found(rows, key):
    """Filter options from the data itself."""
    return {slug(value): value[:1].upper() + value[1:] for value in sorted({row[key] for row in rows})}


def used(rows, key, options):
    return {value: label for value, label in options.items() if any(row[key] == value for row in rows)}


# name: heads (text, sort key, wide), row, filters, sorts, word for the rows, order
TABLES = {
    "power-supplies": ([("Supply", "name", 0), ("Type", "", 0), ("Power at 12 V", "power", 0), ("12 V current", "amps", 0), ("Size", "", 0), ("Connection", "", 0), ("Reports", "", 1), ("Price", "", 0), ("Sources", "", 0)],
        psu_row, lambda rows: {"type": Filter("Type", used(rows, "type", PSU_TYPE)), "power": Filter("Power", {"300": "300 W or more", "400": "400 W or more", "500": "500 W or more"}, "min"),
                               "fanless": Filter("Without a fan", {"200": "200 W or more", "300": "300 W or more"}, "min")},
        {"name": Sort("Name"), "power": Sort("Power", "desc"), "amps": Sort("12 V current", "desc")}, "power supplies"),
    "cooling": ([("Cooler", "name", 0), ("Type", "", 0), ("Mount", "", 0), ("Height", "height", 0), ("Fans", "", 0), ("Reported temperatures", "", 1), ("Sources", "", 0)],
        cooler_row, lambda rows: {"type": Filter("Type", used(rows, "type", COOLER_TYPE))}, {"name": Sort("Name"), "height": Sort("Height")}, "coolers"),
    "accessories": ([("Part", "name", 0), ("Type", "type", 0), ("Result", "", 0), ("Data", "", 0), ("Notes", "", 1), ("Sources", "", 0)],
        accessory_row, lambda rows: {"type": Filter("Type", used(rows, "type", ACCESSORY_TYPE)), "status": Filter("Result", used(rows, "status", STATUS))},
        {"name": Sort("Name"), "type": Sort("Type")}, "parts"),
    "bios": ([("Version", "name", 0), ("Kind", "", 0), ("What it changes", "", 1), ("Known problems", "", 1), ("File", "", 1), ("From", "", 0), ("Sources", "", 0)],
        bios_row, lambda rows: {"base": Filter("Base", found(rows, "base")), "kind": Filter("Kind", used(rows, "kind", BIOS_KIND))}, {"name": Sort("Name")}, "versions"),
    "prices": ([("Date", "date", 0), ("Region", "region", 0), ("Place", "", 0), ("What", "", 0), ("Price", "", 0), ("Kind", "", 0), ("Notes", "", 0), ("Source", "", 0)],
        price_row, lambda rows: {"region": Filter("Region", found(rows, "region")), "what": Filter("What", found(rows, "item")), "kind": Filter("Kind", used(rows, "kind", PRICE_KIND))},
        {"date": Sort("Newest", "desc"), "region": Sort("Region")}, "prices"),
    "faults": ([("What you see", "", 1), ("Cause", "", 1), ("Repair", "", 1), ("Evidence", "", 0), ("Sources", "", 0)],
        fault_row, lambda rows: {"evidence": Filter("Evidence", {"several": "Several reports", "one": "One report"})}, {}, "faults"),
}


def build(name):
    heads, read, filters_of, sorts, unit = TABLES[name]
    rows = json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
    if name == "prices":
        rows.sort(key=lambda row: row["date"], reverse=True)
    head = tag("tr", "".join(tag("th", text(label), data_sort=key or None, class_="data-wide" if wide else None) for label, key, wide in heads))
    items = []
    for row in rows:
        cells, values, order = read(row)
        items.append(filters.item("tr", "".join(tag("td", cell) for cell in cells), values, order, id=row["id"]))
    add = link(f"https://github.com/elektricM/amd-bc250-docs/edit/main/docs/data/{name}.json", "Add or correct an entry", class_="data-button")
    return f"<style>{STYLE}</style>" + filters.app(f"{name}-data", filters_of(rows), sorts, items, unit, head=head, actions=add)


def on_page_content(html, page, config, files):
    return MARKER.sub(lambda match: build(match.group(1)), html)
