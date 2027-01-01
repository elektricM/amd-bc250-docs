/* Opens the details of a case in a dialog. Its address is #case-id, so it can be shared. */
(function () {
  "use strict";
  var app = document.getElementById("cases"), dialog = document.getElementById("case-dialog");
  if (!app || !dialog || !dialog.showModal || app.dataset.dialog !== undefined) return;
  app.dataset.dialog = "";
  var pushed = false, opener = null;

  function el(tag, name, text) {
    var node = document.createElement(tag);
    if (name) node.className = name;
    if (text) node.textContent = text;
    return node;
  }
  function find(id) {
    return id && app.allItems.filter(function (item) { return item.querySelector(".case-name").id === id; })[0] || null;
  }
  function here() { try { return decodeURIComponent(location.hash.slice(1)); } catch (e) { return ""; } }

  function open(item) {
    opener = item.querySelector(".case-name a");
    var copy = function (selector) { var found = item.querySelector(selector); return found ? found.cloneNode(true) : null; };
    var header = el("header"), name = el("h2", "", item.querySelector(".case-name").textContent), close = el("button", "", "×");
    name.id = "case-dialog-name";
    close.type = "button"; close.setAttribute("aria-label", "Close");
    close.addEventListener("click", function () { dialog.close(); });
    header.append(name, close);

    var body = el("div", "case-dialog-body"), left = el("div"), right = el("div"), picture = copy(".case-photo");
    var image = picture.querySelector("img");
    if (image) { image.sizes = "(max-width: 44.99em) 100vw, 22rem"; image.loading = "eager"; image.removeAttribute("width"); image.removeAttribute("height"); }
    left.append(picture);
    var by = copy(".case-by"), links = copy(".case-links"), credit = copy(".case-credit");
    if (credit) left.append(credit);
    var photos = copy(".case-photos");
    if (photos) left.append(photos);
    if (by) right.append(by);
    if (links) right.append(links);
    right.append(copy(".case-facts"), copy(".case-text"));
    body.append(left, right);
    dialog.replaceChildren(header, body);
    if (!dialog.open) dialog.showModal();
    dialog.scrollTop = 0;
  }

  app.addEventListener("click", function (event) {
    var target = event.target.closest(".case-name a");
    if (!target || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault(); event.stopPropagation();
    /* Not the href: the theme has made that absolute, with the filters from when the page loaded */
    history.pushState(history.state, "", "#" + target.parentNode.id);
    pushed = true;
    open(target.closest(".case"));
  });
  dialog.addEventListener("click", function (event) { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener("close", function () {
    if (!find(here())) return;
    if (pushed) history.back(); else history.replaceState(history.state, "", location.pathname + location.search);
  });
  /* Back closes the details, forward opens them again. The theme must not see these
     steps: it would load the whole page again and lose the place in the list */
  var path = location.pathname;
  function follow(event) {
    if (!app.isConnected) { window.removeEventListener(event.type, follow, true); return; }
    var item = location.pathname === path && find(here());
    if (!item && !pushed) return;
    event.stopImmediatePropagation();
    if (item) { pushed = true; if (!dialog.open) open(item); return; }
    pushed = false;
    if (dialog.open) dialog.close();
    /* Going back moves the focus to the top of the page: return it to the card */
    setTimeout(function () { if (opener && opener.isConnected) opener.focus({ preventScroll: true }); opener = null; }, 60);
  }
  window.addEventListener("popstate", follow, true);
  if (find(here())) { find(here()).scrollIntoView({ block: "center" }); open(find(here())); }
})();
