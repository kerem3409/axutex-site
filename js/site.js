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
