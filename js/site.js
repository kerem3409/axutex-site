// AXUTEX site script: mobile menu, language preference, contact form, workwear catalogue.
(function () {
  var root = document.documentElement;

  // Mobile menu
  var tg = document.getElementById("bg"), mm = document.getElementById("mm");
  function closeMenu() { root.classList.remove("menu-open"); tg.setAttribute("aria-expanded", "false"); }
  if (tg) {
    tg.onclick = function () {
      var o = root.classList.toggle("menu-open");
      tg.setAttribute("aria-expanded", o ? "true" : "false");
    };
    mm.querySelectorAll("a").forEach(function (a) { a.addEventListener("click", closeMenu); });
    window.addEventListener("resize", function () { if (innerWidth > 860) closeMenu(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeMenu(); });
  }

  // Remember the language the visitor picks
  document.querySelectorAll(".header-lang a").forEach(function (a) {
    a.addEventListener("click", function () { try { localStorage.setItem("axl", a.dataset.l); } catch (x) {} });
  });

  // Contact form: opens e-mail or WhatsApp with a ready message
  var f = document.getElementById("f");
  if (f) {
    var via = "m";
    document.getElementById("sm").onclick = function () { via = "m"; };
    document.getElementById("sw").onclick = function () { via = "w"; };
    var q = new URLSearchParams(location.search).get("urun");
    if (q && /^AXU-\d{3}$/.test(q)) document.getElementById("c").value = AX.wq + q;
    f.onsubmit = function (e) {
      e.preventDefault();
      var n = document.getElementById("a").value.trim(), m = document.getElementById("b").value.trim(),
          t = document.getElementById("c").value.trim(), co = document.getElementById("d").value.trim();
      var msg = AX.wg + n + (co ? " (" + co + ")" : "") + ".\n" + t + (m ? "\n" + AX.we + m : "");
      if (via === "m") {
        location.href = "mailto:info@axutex.com?subject=" + encodeURIComponent(AX.ms + (co ? " – " + co : "")) + "&body=" + encodeURIComponent(msg);
        return;
      }
      var u = "https://wa.me/905367040944?text=" + encodeURIComponent(msg);
      var w = null; try { w = window.open(u, "_blank"); } catch (x) {}
      if (!w) location.href = u;
    };
  }

  // Products page: category tabs and product window
  var ud = document.getElementById("uk-data");
  if (ud) {
    var U = JSON.parse(ud.textContent), dlg = document.getElementById("uk-dlg"), $ = function (i) { return document.getElementById(i); };
    var el = function (tag, text) { var e = document.createElement(tag); if (text) e.textContent = text; return e; };
    var uc = document.querySelectorAll(".uk-card");
    var ut = document.querySelectorAll(".uk-tabs button");
    ut.forEach(function (b) {
      b.onclick = function () {
        ut.forEach(function (x) { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        uc.forEach(function (c) { c.hidden = !(b.dataset.c === "all" || c.dataset.cat === b.dataset.c); });
      };
    });
    var mark = function (box, btn) { Array.prototype.forEach.call(box.children, function (x) { x.classList.toggle("on", x === btn); }); };
    var gallery = function (list, alt) {
      var box = $("uk-th"), main = $("uk-img");
      box.textContent = ""; box.hidden = list.length < 2;
      main.src = list[0]; main.alt = alt;
      list.forEach(function (src, i) {
        var b = el("button"), im = el("img"); b.type = "button"; im.src = src; im.alt = alt + " " + (i + 1); b.appendChild(im);
        b.onclick = function () { main.src = src; mark(box, b); };
        box.appendChild(b);
        if (!i) b.className = "on";
      });
    };
    var open = function (id) {
      var p = U.p[id]; if (!p) return;
      $("uk-c").textContent = p.cat; $("uk-n").textContent = p.name; $("uk-d").textContent = p.desc;
      $("uk-no").textContent = p.note;
      var s = $("uk-s"); s.textContent = "";
      p.specs.forEach(function (r) { var d = el("div"); d.appendChild(el("dt", r[0])); d.appendChild(el("dd", r[1])); s.appendChild(d); });
      var sw = $("uk-sw"), cl = $("uk-cl"); sw.textContent = ""; sw.hidden = cl.hidden = !p.colors.length;
      var wa = function (color) {
        $("uk-wa").href = "https://wa.me/905367040944?text=" + encodeURIComponent(U.msg.replace("{p}", p.name + (color ? " (" + color + ")" : "")));
      };
      var pick = function (c, b) {
        mark(sw, b); cl.textContent = U.colour + ": " + c.name; wa(c.name);
        gallery(c.imgs.length ? c.imgs : p.imgs, p.name + " – " + c.name);
      };
      p.colors.forEach(function (c) {
        var b = el("button"); b.type = "button"; b.title = c.name; b.setAttribute("aria-label", c.name); b.style.background = c.hex;
        b.onclick = function () { pick(c, b); };
        sw.appendChild(b);
      });
      if (p.colors.length) pick(p.colors[0], sw.firstChild); else { gallery(p.imgs, p.name); wa(); }
      dlg.showModal(); dlg.scrollTop = 0;
    };
    uc.forEach(function (c) { c.onclick = function () { open(c.dataset.id); }; });
    dlg.querySelector(".uk-x").onclick = function () { dlg.close(); };
    dlg.onclick = function (e) { if (e.target === dlg) dlg.close(); };
  }

  // Workwear catalogue: category tabs and colour swatches
  var tabs = document.querySelectorAll(".ktabs button");
  tabs.forEach(function (b) {
    b.onclick = function () {
      tabs.forEach(function (x) { x.classList.toggle("on", x === b); x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      document.querySelectorAll(".kcard").forEach(function (c) { c.hidden = !(b.dataset.c === "all" || c.dataset.cat === b.dataset.c); });
    };
  });
  document.querySelectorAll(".kcard").forEach(function (c) {
    var img = c.querySelector("img"), lab = c.querySelector(".kcol");
    c.querySelectorAll(".sw button").forEach(function (s) {
      s.onclick = function () {
        c.querySelectorAll(".sw button").forEach(function (x) { x.classList.toggle("on", x === s); x.setAttribute("aria-pressed", x === s ? "true" : "false"); });
        img.src = s.dataset.img; img.alt = s.dataset.alt; lab.textContent = s.title;
      };
    });
  });
})();
