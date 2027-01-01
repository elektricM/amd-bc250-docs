/* Search, filter and sort for every .data-app block. The items are in the page already. */
(function () {
  "use strict";

  function start(app) {
    var rules = JSON.parse(app.dataset.rules), unit = app.dataset.unit;
    var form = app.querySelector(".data-form"), status = app.querySelector(".data-status"), reset = app.querySelector(".data-reset");
    var list = app.querySelector(".data-list"), rest = app.querySelector(".data-list-unknown"), title = app.querySelector(".data-unknown-title");
    var reversed = false;  /* a second click on a table head turns the order around */
    var heads = Array.from(app.querySelectorAll("th[data-sort]"));
    var keys = Object.keys(rules), selects = {}, options = {};
    var items = Array.from(list.children).map(function (node, place) {
      var values = {};
      keys.forEach(function (key) { values[key] = (node.getAttribute("data-f-" + key) || "").split(" ").filter(Boolean); });
      return { node: node, place: place, values: values, text: null };
    });
    app.allItems = items.map(function (item) { return item.node; });  /* also those a filter has taken out */
    keys.forEach(function (key) {
      selects[key] = form.elements[key];
      options[key] = Array.from(selects[key].options).filter(function (o) { return o.value; }).map(function (o) { return { node: o, value: o.value, text: o.textContent }; });
    });

    /* Labels and "?" stay out of the search, or "cooler" would find every case */
    function text(item) {
      if (item.text === null) {
        var copy = item.node.cloneNode(true);
        copy.querySelectorAll("dt, summary, [data-nosearch]").forEach(function (n) { n.remove(); });
        copy.querySelectorAll("*").forEach(function (n) { n.append(" "); });
        item.text = copy.textContent.toLowerCase().replace(/\s+/g, " ");
      }
      return item.text;
    }

    /* "yes", "no", or "unknown" when the value is not stated. A value "lop-?" is a LOP of unstated model */
    function test(values, key, wanted) {
      if (!values.length) return "unknown";
      var how = rules[key][1];
      if (how === "max") return values.some(function (v) { return Number(v) <= Number(wanted); }) ? "yes" : "no";
      if (how === "min") return values.some(function (v) { return Number(v) >= Number(wanted); }) ? "yes" : "no";
      if (values.indexOf(wanted) > -1) return "yes";
      return values.some(function (v) { return v.slice(-1) === "?" && wanted.indexOf(v.slice(0, -1)) === 0; }) ? "unknown" : "no";
    }

    function order(key) {
      var option = form.elements.sort && form.elements.sort.selectedOptions[0];
      var down = (option && option.dataset.direction === "desc") !== reversed ? -1 : 1;
      return function (a, b) {
        if (!key) return a.place - b.place;
        var x = a.node.getAttribute("data-s-" + key), y = b.node.getAttribute("data-s-" + key);
        if (x === null || y === null) return (x === null) - (y === null) || a.place - b.place;
        var numbers = x !== "" && y !== "" && !isNaN(x) && !isNaN(y);
        return down * (numbers ? x - y : x.localeCompare(y, "en", { sensitivity: "base" })) || a.place - b.place;
      };
    }

    function render() {
      var words = form.elements.q.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      var set = keys.filter(function (key) { return selects[key].value; });
      var yes = [], unknown = [], missing = {}, counts = {};
      keys.forEach(function (key) { counts[key] = options[key].map(function () { return 0; }); });
      items.forEach(function (item) {
        if (words.some(function (word) { return text(item).indexOf(word) < 0; })) return;
        var result = {}, no = 0, open = 0;
        set.forEach(function (key) {
          result[key] = test(item.values[key], key, selects[key].value);
          if (result[key] === "no") no++; else if (result[key] === "unknown") open++;
        });
        if (!no) {
          (open ? unknown : yes).push(item);
          set.forEach(function (key) { if (result[key] === "unknown") missing[key] = true; });
        }
        /* The number behind an option: matches when that option is picked and the others stay */
        keys.forEach(function (key) {
          var others = result[key] === undefined ? no + open : no + open - (result[key] === "yes" ? 0 : 1);
          if (!others) options[key].forEach(function (o, i) { if (test(item.values[key], key, o.value) === "yes") counts[key][i]++; });
        });
      });
      keys.forEach(function (key) {
        selects[key].classList.toggle("is-set", !!selects[key].value);
        options[key].forEach(function (o, i) { o.node.textContent = o.value === selects[key].value ? o.text : o.text + " – " + counts[key][i]; });
      });

      var compare = order(form.elements.sort ? form.elements.sort.value : "");
      var nodes = function (found) { return found.sort(compare).map(function (item) { return item.node; }); };
      heads.forEach(function (th) {
        var down = (th.dataset.direction === "desc") !== reversed;
        if (form.elements.sort.value === th.dataset.sort) th.setAttribute("aria-sort", down ? "descending" : "ascending"); else th.removeAttribute("aria-sort");
      });
      list.replaceChildren.apply(list, nodes(yes));
      rest.replaceChildren.apply(rest, nodes(unknown));
      var names = keys.filter(function (key) { return missing[key]; }).map(function (key) { return rules[key][0]; });
      title.textContent = names.join(" or ") + " not stated – " + unknown.length;
      [rest, title.closest("tbody") || title].forEach(function (node) { node.hidden = !unknown.length; });

      var active = words.length || set.length;
      status.textContent = active ? yes.length + " of " + items.length + " " + unit : items.length + " " + unit;
      if (unknown.length) {
        var jump = document.createElement("button");
        jump.type = "button"; jump.className = "data-jump"; jump.textContent = "+ " + unknown.length + " not stated";
        jump.addEventListener("click", function () { title.scrollIntoView(); title.focus({ preventScroll: true }); });
        status.append(" ", jump);
      }
      reset.hidden = !active;
      save();
    }

    /* The selection is in the address, so it can be shared */
    function save() {
      var url = new URL(location.href);
      ["q", "sort"].concat(keys).forEach(function (key) {
        var value = form.elements[key] ? form.elements[key].value.trim() : "";
        if (value) url.searchParams.set(key, value); else url.searchParams.delete(key);
      });
      if (reversed) url.searchParams.set("reverse", "1"); else url.searchParams.delete("reverse");
      if (url.href !== location.href) history.replaceState(history.state, "", url.href);
    }
    function load() {
      var params = new URLSearchParams(location.search);
      ["q", "sort"].concat(keys).forEach(function (key) {
        var field = form.elements[key];
        if (!field) return;
        field.value = params.get(key) || "";
        if (field.selectedIndex < 0) field.value = "";
      });
      reversed = params.get("reverse") === "1" && !!form.elements.sort && !!form.elements.sort.value;
    }

    var timer;
    form.addEventListener("submit", function (event) { event.preventDefault(); render(); });
    form.addEventListener("change", function (event) { if (event.target.name === "sort") reversed = false; if (event.target.name !== "q") render(); });
    form.elements.q.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(render, 150); });
    reset.addEventListener("click", function () {
      form.elements.q.value = "";
      keys.forEach(function (key) { selects[key].value = ""; });
      render();
      form.elements.q.focus({ preventScroll: true });
    });
    heads.forEach(function (th) {
      var button = document.createElement("button"), option = Array.from(form.elements.sort.options).filter(function (o) { return o.value === th.dataset.sort; })[0];
      if (!option) return;
      th.dataset.direction = option.dataset.direction;
      button.type = "button"; button.className = "data-head"; button.append.apply(button, Array.from(th.childNodes));
      th.append(button);
      button.addEventListener("click", function () {
        reversed = form.elements.sort.value === th.dataset.sort && !reversed;
        form.elements.sort.value = th.dataset.sort;
        render();
      });
    });
    var more = form.querySelector(".data-more");
    function expand(open) { form.classList.toggle("is-open", open); more.setAttribute("aria-expanded", String(open)); }
    load();
    if (more) {
      more.addEventListener("click", function () { expand(!form.classList.contains("is-open")); });
      expand(keys.some(function (key) { return selects[key].value && selects[key].closest(".data-field-more"); }));
    }
    form.hidden = false;
    render();
  }

  document.querySelectorAll(".data-app:not([data-ready])").forEach(function (app) {
    app.dataset.ready = "";
    start(app);
  });
})();
