"""Filter, sort and search parts that any data page can use. filters.js does the work in the browser.

    import filters
    FILTERS = {"vendor": filters.Filter("Vendor", {"amd": "AMD"}), "watts": filters.Filter("Power", {"300": "300 W"}, "min")}
    row = filters.item("tr", cells, {"vendor": ["amd"], "watts": [350]}, {"fps": 61})
    html = filters.app("gpus", FILTERS, {"fps": filters.Sort("Fastest", "desc")}, [row], "GPUs", head='<tr><th>GPU</th><th data-sort="fps">FPS</th></tr>')

A table head with data-sort="key" sorts by a click, a second click turns the order around.
The key must be in the sorts too.

An item with an empty list for a filter counts as "not stated": it moves to a group of
its own below the matches, so a filter never hides it silently. Without JavaScript the
whole list is there, in the order it is given.
"""
import json
from html import escape
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent


class Filter(NamedTuple):
    label: str
    options: dict  # value: text
    compare: str = "is"  # "is": equal, "max": value up to the choice, "min": value from the choice


class Sort(NamedTuple):
    label: str
    direction: str = "asc"  # or "desc". Items without the value come last


def tag(name, text="", /, **attributes):
    """HTML element. text is HTML, attribute values are escaped, None leaves one out."""
    parts = "".join(f' {key.rstrip("_").replace("_", "-")}="{escape(str(value))}"' for key, value in attributes.items() if value is not None)
    return f"<{name}{parts}>{text}</{name}>"


def link(url, text, **attributes):
    return tag("a", escape(text), href=url, target="_blank", rel="noopener", **attributes)


def item(name, html, values, sorts, /, **attributes):
    """One row or card. values: filter key to list, sorts: sort key to number, text or None."""
    data = {"data_f_" + key: " ".join(map(str, found)) for key, found in values.items()}
    data |= {"data_s_" + key: value for key, value in sorts.items()}
    return tag(name, html, **data, **attributes)


def _select(app_id, key, label, options, more=False):
    return tag("div", tag("label", label, for_=f"{app_id}-{key}") + tag("select", options, id=f"{app_id}-{key}", name=key), class_="data-field data-field-more" if more else "data-field")


def app(app_id, filters, sorts, items, unit, head=None, first_sort="Default", actions="", item_class="", first=4):
    """The whole block. With head (a <tr>) it is a table, without it a list of cards.

    A phone shows the first few filters, the others come with the button "More filters".
    """
    search = tag("div", tag("label", "Search", for_=f"{app_id}-q")
                 + f'<input type="search" id="{app_id}-q" name="q" autocomplete="off" spellcheck="false">', class_="data-field data-field-search")
    fields = [search]
    for place, (key, one) in enumerate(filters.items()):
        options = tag("option", "Any", value="") + "".join(tag("option", escape(text), value=value) for value, text in one.options.items())
        fields.append(_select(app_id, key, one.label, options, place >= first))
    if sorts:
        options = tag("option", first_sort, value="") + "".join(tag("option", escape(one.label), value=key, data_direction=one.direction) for key, one in sorts.items())
        fields.append(_select(app_id, "sort", "Sort by", options))
    rules = json.dumps({key: [one.label, one.compare] for key, one in filters.items()})
    if len(filters) > first:
        fields.append(tag("button", "More filters", type="button", class_="data-button data-more", aria_expanded="false"))
    bar = tag("div", tag("p", f"{len(items)} {unit}", class_="data-status", role="status")
              + tag("button", "Clear filters", type="button", class_="data-button data-reset", hidden="") + actions, class_="data-bar")
    rows = "\n".join(items)
    if head is None:
        lists = (tag("ul", rows, class_=f"data-list {item_class}".strip()) + tag("h2", class_="data-unknown-title", tabindex="-1", hidden="")
                 + tag("ul", class_=f"data-list-unknown {item_class}".strip(), hidden=""))
    else:
        title = tag("tbody", tag("tr", tag("th", class_="data-unknown-title", tabindex="-1", colspan=head.count("<th"), scope="rowgroup")), hidden="")
        lists = tag("div", tag("table", tag("thead", head) + tag("tbody", rows, class_="data-list") + title + tag("tbody", class_="data-list-unknown", hidden="")),
                    class_="data-table")
    return "\n".join([
        f"<style>{(HERE / 'filters.css').read_text(encoding='utf-8')}</style>",
        tag("div", tag("form", "".join(fields), class_="data-form", role="search", hidden="") + bar + lists,
            class_="data-app", id=app_id, data_rules=rules, data_unit=unit),
        f"<script>{(HERE / 'filters.js').read_text(encoding='utf-8')}</script>",
    ])
