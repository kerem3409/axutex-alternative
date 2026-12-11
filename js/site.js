// AXUTEX alternative: header, mobile menu, language preference, scroll reveals, light parallax, quote form, workwear catalogue.
(function () {
  var root = document.documentElement;
  root.classList.add("js");
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Header: solid after scrolling, hides on fast scroll down, returns on scroll up
  var hd = document.getElementById("hd"), lastY = 0;
  function onScroll() {
    var y = window.scrollY || 0;
    hd.classList.toggle("sc", y > 20);
    if (!root.classList.contains("menu-open")) hd.classList.toggle("hide", y > 400 && y > lastY + 4);
    if (y < lastY - 4 || y < 400) hd.classList.remove("hide");
    lastY = y;
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // Mobile menu
  var tg = document.getElementById("bg"), mm = document.getElementById("mm");
  function setMenu(open) {
    root.classList.toggle("menu-open", open);
    tg.setAttribute("aria-expanded", open ? "true" : "false");
  }
  if (tg) {
    tg.onclick = function () { setMenu(!root.classList.contains("menu-open")); };
    mm.querySelectorAll("a").forEach(function (a) { a.addEventListener("click", function () { setMenu(false); }); });
    window.addEventListener("resize", function () { if (innerWidth > 1320) setMenu(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && root.classList.contains("menu-open")) { setMenu(false); tg.focus(); } });
  }

  // Remember the language the visitor picks
  document.querySelectorAll(".lang a").forEach(function (a) {
    a.addEventListener("click", function () { try { localStorage.setItem("axl", a.dataset.l); } catch (x) {} });
  });

  // Reveal on scroll
  var rv = document.querySelectorAll(".rv");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    rv.forEach(function (el) {
      // stagger siblings slightly
      var sib = el.parentElement ? Array.prototype.indexOf.call(el.parentElement.children, el) : 0;
      el.style.transitionDelay = Math.min(sib, 5) * 70 + "ms";
      io.observe(el);
    });
  } else {
    rv.forEach(function (el) { el.classList.add("in"); });
  }

  // Light parallax on selected images (desktop, motion allowed)
  var par = Array.prototype.slice.call(document.querySelectorAll("[data-par]"));
  if (par.length && !reduce && window.matchMedia("(min-width: 760px)").matches) {
    var ticking = false;
    function upd() {
      var vh = innerHeight;
      par.forEach(function (img) {
        var r = img.parentElement.getBoundingClientRect();
        if (r.bottom < -100 || r.top > vh + 100) return;
        var k = parseFloat(img.dataset.par) || 0.05;
        var off = (r.top + r.height / 2 - vh / 2) * -k;
        img.style.transform = "translate3d(0," + off.toFixed(1) + "px,0)";
      });
      ticking = false;
    }
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(upd); } }, { passive: true });
    upd();
  }

  // Quote form: opens e-mail or WhatsApp with a ready message
  var f = document.getElementById("f");
  if (f) {
    var via = "m", $ = function (id) { return document.getElementById(id); };
    $("sm").onclick = function () { via = "m"; };
    $("sw").onclick = function () { via = "w"; };
    var q = new URLSearchParams(location.search).get("urun");
    if (q && /^AXU-\d{3}$/.test(q)) {
      $("c").value = AX.wq + q;
      var r2 = f.querySelectorAll('input[name="ar"]')[1]; if (r2) r2.checked = true;
    }
    f.onsubmit = function (e) {
      e.preventDefault();
      var n = $("a").value.trim(), m = $("b").value.trim(), t = $("c").value.trim(), co = $("d").value.trim(), qty = $("q").value.trim();
      var ok = true;
      [["a", n], ["c", t]].forEach(function (p) {
        var row = $(p[0]).closest(".fr"); row.classList.toggle("err", !p[1]);
        if (!p[1]) { if (ok) $(p[0]).focus(); ok = false; }
      });
      if (!ok) return;
      var ar = f.querySelector('input[name="ar"]:checked');
      var msg = AX.wg + n + (co ? " (" + co + ")" : "") + ".\n" +
        (ar ? AX.f_lab_a + ar.value + "\n" : "") + (qty ? AX.f_lab_q + qty + "\n" : "") + "\n" + t + (m ? "\n\n" + AX.we + m : "");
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
