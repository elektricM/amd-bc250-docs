---
title: Cases & Enclosures
description: Catalogue of BC-250 cases, enclosures, open frames and mounts, sorted by downloads. Filter by PSU, cooler, fan size, printer bed and price.
tags:
  - cases
  - enclosures
  - 3D printing
  - PSU
hide:
  - toc
---

# Cases & Enclosures

**263 designs** for the AMD BC-250, from Printables, MakerWorld, Thingiverse, GitHub, Cults3D, shops, Reddit and Discord. Pick the PSU you have and the size of your printer to see what fits.

The most downloaded cases come first: downloads on Printables and MakerWorld are added together. The two sites may count differently and new cases have had less time, so read the order as a guide, not a rating. [More about the numbers](#how-the-order-works).

<div class="cases-app" id="cases-app" markdown="0">

<noscript><p class="cases-message">The catalogue needs JavaScript to filter and show the cards. The same data is in <a href="https://github.com/elektricM/amd-bc250-docs/blob/main/docs/community/cases-data.json">cases-data.json on GitHub</a>.</p></noscript>

<form class="cases-form" id="cases-form" role="search" aria-label="Filter cases" hidden>
  <div class="cases-field cases-field-search">
    <label for="cases-search">Search</label>
    <input type="search" id="cases-search" name="q" placeholder="Name, designer, PSU model" autocomplete="off" spellcheck="false">
  </div>
  <div class="cases-field">
    <label for="cases-psu">PSU</label>
    <select id="cases-psu" name="psu">
      <option value="">Any PSU</option>
      <option value="flexatx">FlexATX</option>
      <option value="atx">Full ATX</option>
      <option value="sfx">SFX</option>
      <option value="tfx">TFX</option>
      <option value="lop">MeanWell LOP</option>
      <option value="lrs">MeanWell LRS or UHP</option>
      <option value="server">Server PSU (HP, Dell)</option>
      <option value="external">External or in a PC case</option>
      <option value="other">Other or not stated</option>
    </select>
  </div>
  <div class="cases-field">
    <label for="cases-cooler">Cooler</label>
    <select id="cases-cooler" name="cooler">
      <option value="">Any cooler</option>
      <option value="stock">Stock heatsink</option>
      <option value="cpu-cooler">CPU air cooler</option>
      <option value="liquid">Liquid (AIO)</option>
    </select>
  </div>
  <div class="cases-field">
    <label for="cases-fan">Fan size</label>
    <select id="cases-fan" name="fan">
      <option value="">Any fan</option>
      <option value="140">140 mm</option>
      <option value="120">120 mm</option>
      <option value="80">80 or 92 mm</option>
      <option value="40">60 mm or smaller</option>
    </select>
  </div>
  <div class="cases-field">
    <label for="cases-bed">My printer bed</label>
    <select id="cases-bed" name="bed">
      <option value="">Any size</option>
      <option value="180">180 mm (A1 mini)</option>
      <option value="220">220 mm (Ender 3)</option>
      <option value="256">256 mm (A1, P1S, X1C)</option>
      <option value="300">300 mm</option>
      <option value="350">350 mm</option>
    </select>
  </div>
  <div class="cases-field">
    <label for="cases-price">Free or paid</label>
    <select id="cases-price" name="price">
      <option value="">All</option>
      <option value="free">Free download</option>
      <option value="paid">Paid</option>
      <option value="discord">Shared on Discord</option>
      <option value="none">No files published</option>
    </select>
  </div>
  <div class="cases-field">
    <label for="cases-type">Type</label>
    <select id="cases-type" name="type">
      <option value="">All types</option>
      <option value="case">Full case</option>
      <option value="open-frame">Open frame or test bench</option>
      <option value="mount">Mount or adapter</option>
      <option value="part">Mod or part for a case</option>
    </select>
  </div>
  <div class="cases-field">
    <label for="cases-sort">Sort by</label>
    <select id="cases-sort" name="sort">
      <option value="">Most popular</option>
      <option value="new">Newest</option>
      <option value="bed">Smallest printer bed</option>
      <option value="psu">PSU type</option>
      <option value="name">Name A–Z</option>
    </select>
  </div>
</form>

<div class="cases-bar" id="cases-bar" hidden>
  <p class="cases-status" id="cases-status" role="status"></p>
  <label class="cases-unknown" id="cases-unknown-label" hidden><input type="checkbox" id="cases-unknown"> <span id="cases-unknown-text"></span></label>
  <button type="button" class="cases-button" id="cases-reset" hidden>Clear filters</button>
  <button type="button" class="cases-button" id="cases-view" aria-pressed="false">Compact list</button>
</div>

<div class="cases-grid" id="cases-grid"></div>

</div>

## How the order works

- **Ranked by downloads.** A case on both Printables and MakerWorld gets the sum of the two. Each card shows the number per site and the day it was read.
- **GitHub only.** Stars are not downloads, so these cases follow in their own group, sorted by stars.
- **No public numbers.** Thingiverse, Cults3D, Etsy, eBay and Reddit do not let automated tools read their counters, and Discord has none. These cases come last, by name. That says nothing about how good or how popular they are.

The specs come from each listing. A missing line means the listing does not say. The printer bed is the smallest size the listing names, or the printer its MakerWorld print profile was made for. Few of these cases were tested for this site, so read the listing and its comments before you print.

## Add or correct a case

Use the [case form](https://github.com/elektricM/amd-bc250-docs/issues/new?template=add-case.yml), or see [how to add an entry yourself](https://github.com/elektricM/amd-bc250-docs/blob/main/CONTRIBUTING.md#add-a-case-to-the-catalogue).

<style>
.cases-app { --cases-muted: color-mix(in srgb, var(--md-default-fg-color) 80%, var(--md-default-bg-color)); margin: 1rem 0 1.5rem; }
.md-typeset a[href$="#how-the-order-works"]:not(.headerlink):not(.md-nav__link) { text-decoration: underline; }
.cases-app [hidden] { display: none !important; }
.cases-message { padding: 1rem; border: 1px solid var(--md-default-fg-color--lighter); border-radius: 0.3rem; }

/* Filters */
.cases-form { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 0.5rem 0.6rem; }
.cases-field { display: flex; flex-direction: column; min-width: 0; }
.cases-field label { font-size: 0.64rem; font-weight: 600; margin-bottom: 0.12rem; }
.cases-field input, .cases-field select {
  width: 100%; height: 1.9rem; padding: 0 0.45rem; box-sizing: border-box;
  font: inherit; font-size: 0.7rem; border-radius: 0.25rem;
  color: var(--md-default-fg-color); background-color: var(--md-default-bg-color);
  border: 1px solid var(--md-default-fg-color--light);
}
[data-md-color-scheme="slate"] .cases-field select { color-scheme: dark; }
.cases-field select.is-set { border-color: var(--md-primary-fg-color); box-shadow: inset 0 0 0 1px var(--md-primary-fg-color); font-weight: 600; }
.cases-app :is(input, select, button, a, summary):focus-visible { outline: 0.12rem solid var(--md-accent-fg-color); outline-offset: 0.1rem; }

.cases-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 0.35rem 0.8rem; margin: 0.7rem 0 0.2rem; font-size: 0.7rem; }
.md-typeset .cases-status { margin: 0; font-weight: 600; margin-right: auto; }
.cases-unknown { display: inline-flex; align-items: center; gap: 0.3rem; cursor: pointer; }
.cases-button {
  padding: 0.25rem 0.6rem; border-radius: 0.25rem; cursor: pointer; font-size: 0.66rem;
  border: 1px solid var(--md-default-fg-color--light); color: var(--md-default-fg-color);
}
.cases-button:hover, .cases-button[aria-pressed="true"] { background: var(--md-default-fg-color--lightest); }

/* Groups and cards */
.md-typeset .cases-group { margin: 1.1rem 0 0.1rem; padding: 0; border: 0; font-size: 0.85rem; font-weight: 700; }
.md-typeset .cases-group-note { margin: 0 0 0.3rem; font-size: 0.66rem; color: var(--cases-muted); }
/* Long selectors: the theme has its own rules for lists */
.md-typeset .cases-app ul.cases-list {
  list-style: none; margin: 0.5rem 0 0; padding: 0;
  display: grid; grid-template-columns: repeat(auto-fill, minmax(11.5rem, 1fr)); gap: 0.7rem;
}
.md-typeset .cases-app .cases-list > li {
  margin: 0; display: flex; flex-direction: column; overflow: hidden; scroll-margin-top: 4rem;
  border: 1px solid var(--md-default-fg-color--lighter); border-radius: 0.35rem;
  background: var(--md-default-bg-color);
  content-visibility: auto; contain-intrinsic-size: auto 19rem;
}
.md-typeset .cases-list > li:target { border-color: var(--md-accent-fg-color); box-shadow: 0 0 0 2px var(--md-accent-fg-color); }
.case-photo { position: relative; flex: none; aspect-ratio: 16 / 10; background: var(--md-default-fg-color--lightest); overflow: hidden; }
.case-photo img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.case-photo span { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; font-size: 0.66rem; color: var(--cases-muted); }
.case-body { flex: 1; display: flex; flex-direction: column; gap: 0.3rem; padding: 0.5rem 0.6rem 0.6rem; min-width: 0; }
.md-typeset .case-name { margin: 0; font-size: 0.78rem; font-weight: 700; line-height: 1.3; overflow-wrap: anywhere; }
.md-typeset .case-name a { color: inherit; text-decoration: underline; text-decoration-color: var(--md-default-fg-color--lighter); text-underline-offset: 0.15em; }
.md-typeset .case-name a:hover { text-decoration-color: currentColor; }
.md-typeset .case-body p { margin: 0; font-size: 0.66rem; line-height: 1.45; }
.md-typeset .case-by { color: var(--cases-muted); }
.md-typeset .case-count strong { font-size: 0.78rem; }
.case-tags { display: flex; flex-wrap: wrap; gap: 0.25rem; }
.case-tag { font-size: 0.6rem; font-weight: 600; line-height: 1.5; padding: 0 0.35rem; border-radius: 0.2rem; background: var(--md-default-fg-color--lightest); }
.case-tag-free { background: #d7efd9; color: #14521a; }
.case-tag-paid { background: #ffe3c7; color: #7a3200; }
[data-md-color-scheme="slate"] .case-tag-free { background: #1d4a23; color: #c3ecc6; }
[data-md-color-scheme="slate"] .case-tag-paid { background: #5e2f0c; color: #ffd9b8; }
.md-typeset .case-specs { margin: 0; display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 0.05rem 0.5rem; font-size: 0.66rem; line-height: 1.45; }
.md-typeset .case-specs dt { color: var(--cases-muted); }
.md-typeset .case-specs dd { margin: 0; overflow-wrap: anywhere; }
.md-typeset .case-text.is-short { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
.case-more { align-self: flex-start; padding: 0.1rem 0; font-size: 0.66rem; cursor: pointer; text-decoration: underline; color: var(--md-default-fg-color); }
.case-links { display: flex; flex-wrap: wrap; gap: 0.3rem; margin-top: auto; padding-top: 0.2rem; }
.md-typeset .case-links a {
  font-size: 0.64rem; padding: 0.15rem 0.45rem; border-radius: 0.25rem; color: var(--md-default-fg-color);
  border: 1px solid var(--md-default-fg-color--light); text-decoration: none;
}
.md-typeset .case-links a:hover { background: var(--md-default-fg-color--lightest); }

/* Compact list: no description, licence or date */
.md-typeset .is-compact :is(.case-text, .case-more, .case-extra) { display: none; }
.md-typeset .cases-app .is-compact ul.cases-list { grid-template-columns: 1fr; gap: 0.4rem; }
.md-typeset .cases-app .is-compact .cases-list > li { flex-direction: row; contain-intrinsic-size: auto 8rem; }
.is-compact .case-photo { width: 7rem; aspect-ratio: auto; }
@media (min-width: 45em) {
  .is-compact .case-body { display: grid; grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr); column-gap: 1rem; align-content: start; }
  .is-compact .case-specs { grid-column: 2; grid-row: 1 / span 5; align-content: start; }
  .is-compact .case-body > :not(.case-specs) { grid-column: 1; }
}
@media (max-width: 44.99em) {
  .cases-form { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .cases-field-search { grid-column: 1 / -1; }
  .cases-field input, .cases-field select { height: 2.2rem; font-size: 16px; }
  .cases-button, .md-typeset .case-links a { padding: 0.35rem 0.6rem; }
  .is-compact .case-photo { width: 5.2rem; }
}
</style>

<script>
(function () {
  "use strict";

  var PSU = {
    flexatx: "FlexATX", atx: "Full ATX", sfx: "SFX", tfx: "TFX", lop: "MeanWell LOP", lrs: "MeanWell LRS or UHP",
    "hp-server": "Server PSU", "server-1f": "Server PSU", external: "External or in a PC case",
    "led-driver": "12V LED power supply", ps3: "PS3 PSU", other: ""
  };
  /* The PSU menu joins a few families */
  var PSU_GROUP = { "hp-server": "server", "server-1f": "server", "led-driver": "other", ps3: "other" };
  var PSU_ORDER = [
    ["flexatx", "FlexATX"], ["atx", "Full ATX"], ["sfx", "SFX"], ["tfx", "TFX"], ["lop", "MeanWell LOP"], ["lrs", "MeanWell LRS or UHP"],
    ["server", "Server PSU"], ["external", "External or in a PC case"], ["other", "Other or not stated"]
  ];
  var COOLING = { stock: "Stock heatsink", "cpu-cooler": "CPU air cooler", liquid: "Liquid (AIO)" };
  var KIND = { "open-frame": "Open frame", mount: "Mount", part: "Mod or part" };
  var SITES = [
    ["printables", "Printables"], ["makerworld", "MakerWorld"], ["thingiverse", "Thingiverse"], ["github", "GitHub"], ["cults3d", "Cults3D"],
    ["ebay", "eBay"], ["etsy", "Etsy"], ["gdrive", "Google Drive"], ["reddit", "Reddit"], ["discord", "Discord"]
  ];
  var FILE_SITES = ["printables", "makerworld", "thingiverse", "github"];
  var DISCORD = "https://discord.gg/8eZfFWhczz";
  var FILTERS = ["psu", "cooler", "fan", "bed", "price", "type"];
  var UNKNOWN = { cooler: "cooler", fan: "fan size", bed: "printer bed" };

  var form = document.getElementById("cases-form");
  var bar = document.getElementById("cases-bar");
  var grid = document.getElementById("cases-grid");
  var statusEl = document.getElementById("cases-status");
  var resetBtn = document.getElementById("cases-reset");
  var viewBtn = document.getElementById("cases-view");
  var unknownBox = document.getElementById("cases-unknown");
  var unknownLabel = document.getElementById("cases-unknown-label");
  var unknownText = document.getElementById("cases-unknown-text");
  if (!form || !grid) return;
  var cases = [];

  function el(tag, props, children) {
    var node = document.createElement(tag);
    Object.keys(props || {}).forEach(function (key) {
      if (key === "class") node.className = props[key];
      else if (key === "text") node.textContent = props[key];
      else node.setAttribute(key, props[key]);
    });
    (children || []).forEach(function (child) { if (child) node.appendChild(child); });
    return node;
  }
  function plural(n, word) { return n.toLocaleString("en") + " " + word + (n === 1 ? "" : "s"); }
  function day(iso) {
    return new Date(iso + "T00:00:00Z").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
  }

  /* ── Work out what the filters and the order need, once per case ── */
  function prepare(c) {
    var stats = c.stats || {};
    var sites = ["printables", "makerworld"].filter(function (s) { return stats[s] && stats[s].downloads !== undefined; });
    c.downloads = sites.length ? sites.reduce(function (sum, s) { return sum + stats[s].downloads; }, 0) : null;
    c.stars = stats.github ? stats.github.stars : null;

    var hasFiles = FILE_SITES.some(function (s) { return c.links[s]; });
    if (c.availability === "commercial") c.price = "paid";
    else if (c.availability === "public" || (c.availability === "wip" && hasFiles)) c.price = "free";
    else if (c.availability === "discord") c.price = "discord";
    else c.price = "none";

    /* "120 × 32 mm" is a size and a thickness: keep only the size */
    var fans = (c.fans || "").replace(/(\d{2,3}) [x×] \d{2,3}(?= mm)/g, "$1").replace(/, \d+ mm thick/, "");
    var sizes = [];
    (fans.match(/\d{2,3}(?=[^+]*mm)/g) || []).forEach(function (n) {
      n = Number(n);
      if (n >= 140) sizes.push("140"); else if (n >= 120) sizes.push("120"); else if (n >= 80) sizes.push("80"); else if (n >= 40 || n === 30) sizes.push("40");
    });
    var families = [c.psu_family].concat(c.psu_also || []);
    c.values = {
      psu: families.map(function (f) { return PSU_GROUP[f] || f; }),
      cooler: c.cooling || [],
      fan: sizes,
      bed: c.bed_mm ? [c.bed_mm] : [],
      price: [c.price],
      type: [c.kind || "case"]
    };
    c.text = [c.name, c.author, c.psu_label, c.fans, c.description, c.licence, KIND[c.kind],
      families.map(function (f) { return PSU[f]; }).join(" "),
      SITES.filter(function (s) { return c.links[s[0]]; }).map(function (s) { return s[1]; }).join(" ")
    ].join(" ").toLowerCase();
    return c;
  }

  /* ── One card, built the first time it is shown ── */
  function photo(c) {
    var box = el("div", { "class": "case-photo" });
    function none() { box.textContent = ""; box.appendChild(el("span", { text: "No photo" })); }
    if (!c.thumbnail) { none(); return box; }
    var img = el("img", { alt: "Photo of " + c.name, loading: "lazy", decoding: "async", referrerpolicy: "no-referrer", width: "320", height: "200" });
    img.addEventListener("error", none);
    img.src = c.thumbnail;
    box.appendChild(img);
    return box;
  }

  function counts(c) {
    var stats = c.stats || {}, parts = [], p = el("p", { "class": "case-count" });
    if (stats.printables) {
      var pr = stats.printables;
      parts.push("Printables " + [
        pr.downloads === undefined ? "" : plural(pr.downloads, "download"), pr.likes === undefined ? "" : plural(pr.likes, "like"), pr.makes ? plural(pr.makes, "make") : ""
      ].filter(Boolean).join(", "));
    }
    if (stats.makerworld) parts.push("MakerWorld " + plural(stats.makerworld.downloads, "download") + ", " + plural(stats.makerworld.likes, "like"));
    if (stats.github) parts.push("GitHub " + plural(stats.github.stars, "star"));
    if (!parts.length) { p.textContent = "No public numbers"; return p; }
    if (c.downloads !== null) p.appendChild(el("strong", { text: plural(c.downloads, "download") }));
    else if (c.stars !== null) p.appendChild(el("strong", { text: plural(c.stars, "GitHub star") }));
    else p.appendChild(el("strong", { text: "No public download count" }));
    p.appendChild(el("br"));
    p.appendChild(document.createTextNode(parts.join(" · ") + " (" + day(stats.date) + ")"));
    return p;
  }

  function tags(c) {
    var label = { free: "Free", paid: "Paid", discord: "On Discord", none: "No files" }[c.price];
    var box = el("div", { "class": "case-tags" }, [el("span", { "class": "case-tag case-tag-" + c.price, text: label })]);
    if (c.availability === "wip") box.appendChild(el("span", { "class": "case-tag", text: "In progress" }));
    if (c.availability === "request") box.appendChild(el("span", { "class": "case-tag", text: "Ask the designer" }));
    if (KIND[c.kind]) box.appendChild(el("span", { "class": "case-tag", text: KIND[c.kind] }));
    if (c.is_remix) box.appendChild(el("span", { "class": "case-tag", text: "Remix" }));
    return box;
  }

  function specs(c) {
    var list = el("dl", { "class": "case-specs" });
    function row(name, value, extra) {
      if (!value) return;
      var props = extra ? { "class": "case-extra" } : {};
      list.appendChild(el("dt", Object.assign({ text: name }, props)));
      list.appendChild(el("dd", Object.assign({ text: value }, props)));
    }
    row("PSU", c.psu_label || PSU[c.psu_family] || "Not stated");
    row("Cooler", (c.cooling || []).map(function (k) { return COOLING[k]; }).join(" or "));
    row("Fans", c.fans);
    row("Bed", c.bed_mm ? c.bed_mm + " mm or larger" : "");
    row("Licence", c.licence, true);
    row("Published", c.published ? day(c.published) : "", true);
    return list;
  }

  function card(c) {
    if (c.node) return c.node;
    var linked = SITES.filter(function (s) { return /^https:\/\//.test(c.links[s[0]] || ""); });
    var main = linked.length ? c.links[linked[0][0]] : "";
    var name = el("h3", { "class": "case-name" }, [
      main ? el("a", { href: main, target: "_blank", rel: "noopener", text: c.name }) : document.createTextNode(c.name)
    ]);
    var text = el("p", { "class": "case-text", text: c.description });
    var links = el("div", { "class": "case-links" });
    linked.forEach(function (s) {
      links.appendChild(el("a", { href: c.links[s[0]], target: "_blank", rel: "noopener", text: s[1], "aria-label": c.name + " on " + s[1] }));
    });
    if (!linked.length && c.price === "discord") {
      links.appendChild(el("a", { href: DISCORD, target: "_blank", rel: "noopener", text: "Discord server", "aria-label": c.name + ": ask on the Discord server" }));
    }
    var more = null;
    if (c.description.length > 130) {
      text.classList.add("is-short");
      more = el("button", { type: "button", "class": "case-more", "aria-expanded": "false", "aria-label": "Read more about " + c.name, text: "Read more" });
      more.addEventListener("click", function () {
        var open = !text.classList.toggle("is-short");
        more.setAttribute("aria-expanded", String(open));
        more.setAttribute("aria-label", (open ? "Read less about " : "Read more about ") + c.name);
        more.textContent = open ? "Read less" : "Read more";
      });
    }
    c.node = el("li", { id: c.id }, [photo(c), el("div", { "class": "case-body" }, [
      name, c.author ? el("p", { "class": "case-by", text: "by " + c.author }) : null,
      counts(c), tags(c), specs(c), text, more, links.children.length ? links : null
    ])]);
    return c.node;
  }

  /* ── Filter ── */
  function readForm() {
    var state = { q: form.q.value.trim().toLowerCase(), sort: form.sort.value };
    FILTERS.forEach(function (f) { state[f] = form[f].value; });
    return state;
  }
  function matches(values, filter, wanted) {
    if (filter === "bed") return values[0] <= Number(wanted);
    return values.indexOf(wanted) > -1;
  }
  /* "yes", "no", or "unknown" when the listing does not state a value that was asked for */
  function test(c, state) {
    var words = state.q.split(/\s+/), unknown = false;
    for (var i = 0; i < words.length; i++) if (c.text.indexOf(words[i]) === -1) return "no";
    for (var j = 0; j < FILTERS.length; j++) {
      var f = FILTERS[j];
      if (!state[f]) continue;
      if (UNKNOWN[f] && !c.values[f].length) unknown = true;
      else if (!matches(c.values[f], f, state[f])) return "no";
    }
    return unknown ? "unknown" : "yes";
  }

  /* ── Order: downloads, then GitHub stars, then cases without numbers ── */
  function byName(a, b) { return a.name.localeCompare(b.name, "en"); }
  function byPopularity(a, b) {
    var level = function (c) { return c.downloads !== null ? 0 : c.stars !== null ? 1 : 2; };
    return level(a) - level(b) || (b.downloads || 0) - (a.downloads || 0) || (b.stars || 0) - (a.stars || 0) || byName(a, b);
  }
  function groups(list, sort) {
    if (sort === "name") return [{ title: "All cases by name", list: list.sort(byName) }];
    list.sort(byPopularity);
    if (sort === "psu") {
      return PSU_ORDER.map(function (g) {
        return { title: g[1], list: list.filter(function (c) { return c.values.psu[0] === g[0]; }) };
      });
    }
    if (sort === "new" || sort === "bed") {
      var key = sort === "new" ? "published" : "bed_mm";
      var known = list.filter(function (c) { return c[key]; }).sort(function (a, b) {
        return sort === "new" ? (a.published < b.published ? 1 : a.published > b.published ? -1 : 0) : a.bed_mm - b.bed_mm;
      });
      return [
        { title: sort === "new" ? "Newest first" : "Smallest printer bed first", list: known },
        { title: sort === "new" ? "Date not known" : "Printer bed not stated", list: list.filter(function (c) { return !c[key]; }) }
      ];
    }
    return [
      { title: "Most downloaded", list: list.filter(function (c) { return c.downloads !== null; }) },
      { title: "On GitHub, by stars", list: list.filter(function (c) { return c.downloads === null && c.stars !== null; }) },
      { title: "No public numbers", note: "The site gives no count that can be read, so these are in order of name.",
        list: list.filter(function (c) { return c.downloads === null && c.stars === null; }) }
    ];
  }

  function saveUrl(state) {
    var url = new URL(location.href);
    ["q", "sort"].concat(FILTERS).forEach(function (key) {
      if (state[key]) url.searchParams.set(key, state[key]); else url.searchParams.delete(key);
    });
    if (url.href !== location.href) history.replaceState(history.state, "", url.href);
  }

  function render() {
    var state = readForm(), yes = [], unknown = [];
    cases.forEach(function (c) {
      var result = test(c, state);
      if (result === "yes") yes.push(c); else if (result === "unknown") unknown.push(c);
    });
    var list = unknownBox.checked ? yes.concat(unknown) : yes;
    var active = state.q || FILTERS.some(function (f) { return state[f]; });
    FILTERS.forEach(function (f) { form[f].classList.toggle("is-set", !!state[f]); });

    var page = document.createDocumentFragment();
    groups(list, state.sort).forEach(function (g) {
      if (!g.list.length) return;
      page.appendChild(el("h2", { "class": "cases-group", text: g.title + " (" + g.list.length + ")" }));
      if (g.note) page.appendChild(el("p", { "class": "cases-group-note", text: g.note }));
      page.appendChild(el("ul", { "class": "cases-list" }, g.list.map(card)));
    });
    if (!list.length) page.appendChild(el("p", { "class": "cases-message", text: "No case matches all of these filters. Try fewer filters or another search word." }));
    grid.textContent = "";
    grid.appendChild(page);

    statusEl.textContent = active ? list.length + " of " + plural(cases.length, "case") : plural(cases.length, "case");
    var missing = Object.keys(UNKNOWN).filter(function (f) { return state[f]; }).map(function (f) { return UNKNOWN[f]; });
    unknownLabel.hidden = !unknown.length;
    unknownText.textContent = "Include " + unknown.length + " that do not state the " + missing.join(" or ");
    resetBtn.hidden = !active;
    saveUrl(state);
  }

  /* ── Events ── */
  var timer;
  form.addEventListener("submit", function (event) { event.preventDefault(); render(); });
  form.addEventListener("change", function (event) { if (event.target.id !== "cases-search") render(); });
  form.q.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(render, 150); });
  unknownBox.addEventListener("change", render);
  resetBtn.addEventListener("click", function () {
    form.q.value = "";
    FILTERS.forEach(function (f) { form[f].value = ""; });
    unknownBox.checked = false;
    render();
    form.q.focus();
  });

  function setView(list) {
    grid.classList.toggle("is-compact", list);
    viewBtn.setAttribute("aria-pressed", String(list));
  }
  viewBtn.addEventListener("click", function () {
    var list = !grid.classList.contains("is-compact");
    setView(list);
    try { localStorage.setItem("bc250-view", list ? "list" : "grid"); } catch (e) { /* storage is off */ }
  });
  try { setView(localStorage.getItem("bc250-view") === "list"); } catch (e) { /* storage is off */ }

  /* ── Start ── */
  grid.appendChild(el("p", { "class": "cases-message", text: "Loading cases…" }));
  fetch(new URL("../cases-data.json", location.href.split(/[?#]/)[0]))
    .then(function (response) {
      if (!response.ok) throw new Error("HTTP " + response.status);
      return response.json();
    })
    .then(function (data) {
      cases = data.map(prepare);
      var params = new URLSearchParams(location.search);
      form.q.value = params.get("q") || "";
      ["sort"].concat(FILTERS).forEach(function (key) {
        form[key].value = params.get(key) || "";
        if (form[key].selectedIndex < 0) form[key].value = "";
      });
      form.hidden = bar.hidden = false;
      render();
      var target = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (target) { location.replace(location.hash); target.scrollIntoView(); }
    })
    .catch(function (error) {
      grid.textContent = "";
      grid.appendChild(el("p", { "class": "cases-message", text: "The case list could not be loaded (" + error.message + "). Reload the page to try again." }));
    });
})();
</script>
