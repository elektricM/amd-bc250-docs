"""Put the tables of docs/measurements into the pages that have a marker for them.

    <!-- measured:games -->                       search, filters and sorting
    <!-- measured:comparisons:compute units -->   plain table, only the entries of one kind

MkDocs runs this at build time. A new measurement is one entry in a data file,
nothing else. The search, filters and sorting come from filters.py.
"""
import datetime
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote, urlsplit

import filters
from data_tables import REPOS
from filters import link, tag

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs/measurements"
MARKER = re.compile(r"<!-- measured:([a-z-]+)(?::([^>]+?))? -->")

KIND = {"measured": "Own test", "report": "One report", "secondhand": "Second-hand", "unlinked": "One board, no link"}
STATUS = {"works": "Runs", "fix": "Runs with a fix", "broken": "Does not run"}
RESOLUTIONS = {"1080p": "1080p", "1440p": "1440p", "4K": "4K"}
LOADS = {"idle": "Idle", "game": "Game", "benchmark": "Benchmark", "ai": "AI", "stress test": "Stress test", "peak": "Highest seen"}


# ── Text ────────────────────────────────────────────────────────────────────

def day(iso):
    parts = [int(part) for part in iso.split("-")]
    date = datetime.date(*parts, *([1] * (3 - len(parts))))
    return f"{date.day} {date:%b %Y}" if len(parts) == 3 else f"{date:%b %Y}"


def number(value):
    return f"{value:,g}" if value < 100000 else f"{value:,}"


def span(row, low, high):
    return f"{number(row[low])}–{number(row[high])}" if high in row else number(row[low])


def fps(row):
    return number(row["fps"]) if "fps" in row else span(row, "fps_from", "fps_to") if "fps_from" in row else ""


def board(row):
    clocks = "/".join(str(row[key]) for key in ("gpu_mhz", "cpu_mhz") if key in row)
    parts = [f"{row['boards']} boards" if "boards" in row else "", f"{row['compute_units']} CU" if "compute_units" in row else "", f"{row['cores']} cores" if "cores" in row else "",
             ("CPU " if "cpu_mhz" in row and "gpu_mhz" not in row else "") + clocks + " MHz" if clocks else "", row.get("memory", "")]
    return escape(", ".join(filter(None, parts)))


def system(row):
    parts = [row.get("os", ""), row.get("kernel", ""), f"Mesa {row['mesa']}" if "mesa" in row else "", row.get("proton", "")]
    return escape(", ".join(filter(None, parts)))


def source(row):
    address = urlsplit(row.get("source", ""))
    where = address.netloc.removeprefix("www.")
    if where == "github.com":
        where = address.path.split("/")[2]
        where = REPOS.get(where, where)
    name = link(row["source"], where) + "<br>" if where else ""
    return name + escape(f"{KIND[row['kind']]}, {day(row['date'])}")


def small(text):
    return "<br>" + tag("small", escape(text)) if text else ""


def token(text):
    return re.sub(r"[^a-z0-9.]+", "-", text.lower()).strip("-")


def cells(*values):
    return "".join(tag("td", value) for value in values)


def head(*names):
    """Each name is a text, or a text and the sort key of that column."""
    return tag("tr", "".join(tag("th", name) if isinstance(name, str) else tag("th", name[0], data_sort=name[1]) for name in names))


def plain(heading, rows):
    return tag("table", tag("thead", heading) + tag("tbody", "\n".join(tag("tr", row) for row in rows)))


def used(rows, key):
    """Filter options: every value the rows have, the most common first."""
    found = [row[key] for row in rows if key in row]
    return {token(str(value)): str(value) for value in sorted(set(found), key=lambda value: (-found.count(value), str(value)))}


def tokens(row, key):
    return [token(str(row[key]))] if key in row else []


def add(name):
    return link(f"https://github.com/elektricM/amd-bc250-docs/edit/main/docs/measurements/{name}.json", "Add a result", class_="data-button")


CU = {"24": "24 (stock)", "36": "36 or more", "40": "40"}


def cu_filter(row):
    """38 counts as "36 or more", and so does 40."""
    value = row.get("compute_units")
    return [] if value is None else ["24"] if value == 24 else ["36", "40"] if value == 40 else ["36"] if value >= 36 else ["other"]


# ── Tables ──────────────────────────────────────────────────────────────────

def upscaling(row):
    text = row.get("upscaler")
    return [] if text is None else ["native" if text == "none" or "Native" in text else "upscaled"]


def games(rows, _):
    rows = [row for row in rows if fps(row)]
    shown = {
        "res": filters.Filter("Resolution", RESOLUTIONS), "cu": filters.Filter("Compute units", CU), "cores": filters.Filter("CPU cores", {"6": "6 (stock)", "8": "8"}),
        "up": filters.Filter("Picture", {"native": "Native", "upscaled": "Upscaled"}), "os": filters.Filter("System", used(rows, "os")),
        "from": filters.Filter("Source", {key: KIND[key] for key in KIND if any(row["kind"] == key for row in rows)}),
    }
    sorts = {"game": filters.Sort("Game"), "fps": filters.Sort("Most FPS", "desc"), "low": filters.Sort("Highest 1% low", "desc"), "date": filters.Sort("Newest", "desc")}
    items = []
    for row in rows:
        picture = [row.get("resolution"), row.get("preset"), "native" if row.get("upscaler") == "none" else row.get("upscaler"),
                   f"frame generation: {row['frame_generation']}" if row.get("frame_generation", "none") != "none" else None, f"ray tracing: {row['ray_tracing']}" if "ray_tracing" in row else None]
        low = number(row["low_1"]) if "low_1" in row else ""
        low += small(" ".join(f"{name} {number(row[key])}" for key, name in (("low_01", "0.1%:"), ("low_5", "5%:"), ("fps_min", "lowest:")) if key in row)).replace("<br>", "<br>" if low else "", 1)
        html = cells(escape(row["game"]), escape(", ".join(filter(None, picture))) + small(row.get("note")), fps(row), low, board(row), system(row), source(row))
        items.append(filters.item("tr", html, {"res": [token(row["resolution"]).upper().replace("P", "p")] if row.get("resolution") in RESOLUTIONS else ["other"] if "resolution" in row else [],
                                               "cu": cu_filter(row), "cores": tokens(row, "cores"), "up": upscaling(row), "os": tokens(row, "os"), "from": [row["kind"]]},
                                  {"game": row["game"], "fps": row.get("fps", row.get("fps_from")), "low": row.get("low_1"), "date": row["date"]}))
    return filters.app("games", shown, sorts, items, "results", first_sort="By game", actions=add("games"),
                       head=head(("Game", "game"), "Settings", ("Average FPS", "fps"), ("1% low", "low"), "Board", "System", ("Source", "date")))


def game_status(rows, _):
    """One line per title. A problem wins over a frame rate, a newer entry over an older one."""
    titles = {}
    for row in rows:
        titles.setdefault(row["game"], []).append(row)
    items = []
    for title, entries in titles.items():
        best = max(entries, key=lambda row: (row["status"] != "works", not fps(row), row["date"]))
        cheat = next((row["anti_cheat"] for row in entries if "anti_cheat" in row), None)
        text = escape(best.get("fix") or (best.get("note") if not fps(best) else None) or "")
        measured = sum(bool(fps(row)) for row in entries)
        if measured:
            text += (". " if text else "") + tag("a", f"{measured} frame rate{'s' * (measured > 1)}", href=f"../frame-rates/?q={quote(title)}")
        html = cells(escape(title), STATUS[best["status"]], text, escape(cheat or ""), system(best), source(best))
        items.append((title.casefold(), filters.item("tr", html, {"runs": [best["status"]], "cheat": [] if cheat is None else ["no" if "supports" in cheat or "runs" in cheat else "yes"]},
                                                     {"game": title, "date": best["date"]})))
    shown = {"runs": filters.Filter("Runs", STATUS), "cheat": filters.Filter("Anti-cheat", {"yes": "Blocks Linux", "no": "Accepts Linux"})}
    return filters.app("game-status", shown, {"game": filters.Sort("Game"), "date": filters.Sort("Newest", "desc")}, [item for _, item in sorted(items)], "games", first_sort="By game", actions=add("games"),
                       head=head(("Game", "game"), "Runs", "Fix or note", "Anti-cheat", "Tested with", ("Source", "date")))


def benchmarks(rows, _):
    shown = {"test": filters.Filter("Test", used(rows, "test")), "cu": filters.Filter("Compute units", CU), "cores": filters.Filter("CPU cores", {"6": "6 (stock)", "8": "8"}),
             "os": filters.Filter("System", used(rows, "os"))}
    sorts = {"score": filters.Sort("Highest score", "desc"), "clock": filters.Sort("Highest GPU clock", "desc"), "date": filters.Sort("Newest", "desc")}
    items = []
    for row in sorted(rows, key=lambda row: (row["test"].casefold(), row.get("settings", ""), row["unit"], -row["score"])):
        html = cells(escape(row["test"]) + small(row.get("settings")), f"{span(row, 'score', 'score_to')} {escape(row['unit'])}", board(row), system(row), escape(row.get("note", "")), source(row))
        items.append(filters.item("tr", html, {"test": tokens(row, "test"), "cu": cu_filter(row), "cores": tokens(row, "cores"), "os": tokens(row, "os")},
                                  {"score": row["score"], "clock": row.get("gpu_mhz"), "date": row["date"]}))
    return filters.app("benchmarks", shown, sorts, items, "scores", first_sort="By test", actions=add("benchmarks"),
                       head=head("Test", ("Score", "score"), ("Board", "clock"), "System", "Note", ("Source", "date")))


def comparisons(rows, change):
    body = []
    for row in rows:
        if row["change"] != change:
            continue
        gain = round((row["value_after"] / row["value_before"] - 1) * 100)
        unit = escape(row["unit"])
        both = escape(row.get("same", "")) + small(row.get("note"))
        body.append(cells(escape(row["test"]), f"{number(row['value_before'])} {unit}" + small(row["before"]), f"{number(row['value_after'])} {unit}" + small(row["after"]),
                          f"{gain:+d}%".replace("-", "−") + small("less is better" if row.get("lower_is_better") else ""), both, source(row)))
    if not body:
        raise ValueError(f"no comparison of {change!r}")
    return plain(head("Test", "Before", "After", "Change", "Same in both", "Source"), body)


def ai(rows, _):
    rows = [row for row in rows if row["task"] == "text"]
    shown = {"model": filters.Filter("Model", dict(sorted(used(rows, "model").items()))), "cu": filters.Filter("Compute units", CU),
             "engine": filters.Filter("Program", {"llama.cpp": "llama.cpp", "ollama": "Ollama", "q36": "q36 (QuarkStar)", "preonstar": "PreonStar"}), "backend": filters.Filter("Backend", {"vulkan": "Vulkan", "rocm": "ROCm"}),
             "speed": filters.Filter("Answer", {"10": "10 tokens/s or more", "30": "30 or more", "60": "60 or more", "100": "100 or more"}, "min")}
    sorts = {"model": filters.Sort("Model"), "prompt": filters.Sort("Fastest prompt", "desc"), "date": filters.Sort("Newest", "desc")}
    items = []
    for row in sorted(rows, key=lambda row: -row["answer_tps"]):
        longer = "; ".join(f"{one['context']}: {number(one['prompt_tps'])} / {number(one['answer_tps'])}" for one in row.get("long", []))
        size = f"{number(row['size_gb'])} GB" if "size_gb" in row else f"{number(row['memory_gib'])} GiB in use" if "memory_gib" in row else ""
        html = cells(escape(row["model"]) + small(", ".join(filter(None, (row.get("quantisation"), size)))), number(row["answer_tps"]), number(row["prompt_tps"]),
                     escape(row["context"]) + small(longer), escape(f"{row['engine']}, {row['backend']}") + small(row.get("note")), board(row), system(row), source(row))
        items.append(filters.item("tr", html, {"model": tokens(row, "model"), "cu": cu_filter(row), "engine": [token(row["engine"]).split("-")[0]], "backend": tokens(row, "backend"), "speed": [row["answer_tps"]]},
                                  {"model": row["model"], "answer": row["answer_tps"], "prompt": row["prompt_tps"], "date": row["date"]}))
    sorts["answer"] = filters.Sort("Fastest answer", "desc")
    return filters.app("ai", shown, sorts, items, "results", first_sort="Fastest answer first", actions=add("ai"),
                       head=head(("Model", "model"), ("Answer, tokens/s", "answer"), ("Prompt, tokens/s", "prompt"), "Prompt length", "Program", "Board", "System", ("Source", "date")))


def pictures(rows, _):
    body = []
    for row in rows:
        if row["task"] != "text":
            time = f"{row['seconds'] / 60:g} min" if row["seconds"] >= 600 else f"{number(row['seconds'])} s"
            body.append(cells(escape(row["model"]) + small(row.get("quantisation")), escape(row.get("output", "")), str(row.get("steps", "")), time, f"{number(row['memory_gib'])} GiB" if "memory_gib" in row else "",
                              escape(f"{row['engine']}, {row['backend']}") + small(row.get("note")), board(row), source(row)))
    return plain(head("Model", "Size", "Steps", "Time", "Memory", "Program", "Board", "Source"), body)


def emulation(rows, _):
    shown = {"system": filters.Filter("Console", used(rows, "system")), "from": filters.Filter("Source", {key: KIND[key] for key in KIND if any(row["kind"] == key for row in rows)})}
    items = []
    for row in sorted(rows, key=lambda row: (row["system"].casefold(), row["game"].casefold())):
        speed = fps(row) or ("Does not run" if row["status"] == "broken" else "Runs")
        html = cells(escape(row["system"]), escape(row["game"]) + small(row.get("resolution")), escape(row.get("emulator", "Not stated")), speed, escape(row.get("note", "")), ", ".join(filter(None, (board(row), system(row)))), source(row))
        items.append(filters.item("tr", html, {"system": tokens(row, "system"), "from": [row["kind"]]}, {"game": row["game"], "fps": row.get("fps", row.get("fps_from")), "date": row["date"]}))
    return filters.app("emulation", shown, {"game": filters.Sort("Game"), "fps": filters.Sort("Most FPS", "desc"), "date": filters.Sort("Newest", "desc")}, items, "results", first_sort="By console", actions=add("emulation"),
                       head=head("Console", ("Game", "game"), "Emulator", ("FPS", "fps"), "Note", "Board", ("Source", "date")))


def power(rows, where):
    body = []
    for row in rows:
        if row["measured_at"] != where:
            continue
        watts = f"{number(row['watts'])} W" if "watts" in row else f"{number(row['watts_from'])}–{number(row['watts_to'])} W"
        body.append(cells(LOADS[row["load"]] + small(row.get("detail")), watts, board(row), escape(row.get("os", "")), escape(row.get("note", "")), source(row)))
    if not body:
        raise ValueError(f"no power entry measured at {where!r}")
    return plain(head("Load", "Power", "Board", "System", "Note", "Source"), body)


TABLES = {"games": ("games", games), "game-status": ("games", game_status), "benchmarks": ("benchmarks", benchmarks), "comparisons": ("comparisons", comparisons),
          "ai": ("ai", ai), "pictures": ("ai", pictures), "emulation": ("emulation", emulation), "power": ("power", power)}


def on_page_content(html, page, config, files):
    def table(match):
        file, build = TABLES[match[1]]
        return build(json.loads((DATA / f"{file}.json").read_text(encoding="utf-8")), match[2])
    return MARKER.sub(table, html)
