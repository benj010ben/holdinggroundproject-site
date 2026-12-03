/* Holding Ground — site behavior. Everything here is enhancement: the pages read fully without it. */
(function () {
  "use strict";
  var doc = document.documentElement;

  // Mobile menu
  var btn = document.querySelector(".menu-btn");
  var links = document.getElementById("nav-links");
  if (btn && links) {
    var setOpen = function (open) {
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      links.classList.toggle("open", open);
    };
    btn.addEventListener("click", function () {
      setOpen(btn.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && btn.getAttribute("aria-expanded") === "true") {
        setOpen(false);
        btn.focus();
      }
    });
    window.matchMedia("(min-width: 901px)").addEventListener("change", function (m) {
      if (m.matches) setOpen(false);
    });
  }

  // Manifesto pager (tabs). Without JS all four articles show stacked.
  var m = document.querySelector("[data-manifesto]");
  if (m) {
    var tabs = Array.prototype.slice.call(m.querySelectorAll(".m-tab"));
    var arts = Array.prototype.slice.call(m.querySelectorAll(".m-art"));
    var segs = Array.prototype.slice.call(m.querySelectorAll(".m-segs span"));
    var count = m.querySelector("[data-m-count]");
    var i = 0;
    var show = function (n, focusTab) {
      i = (n + arts.length) % arts.length;
      arts.forEach(function (a, k) { a.hidden = k !== i; });
      tabs.forEach(function (t, k) {
        t.setAttribute("aria-selected", k === i ? "true" : "false");
        t.tabIndex = k === i ? 0 : -1;
      });
      segs.forEach(function (s, k) { s.classList.toggle("on", k <= i); });
      if (count) count.textContent = "0" + (i + 1);
      if (focusTab) tabs[i].focus();
    };
    tabs.forEach(function (t, k) {
      t.addEventListener("click", function () { show(k); });
      t.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight") { e.preventDefault(); show(i + 1, true); }
        if (e.key === "ArrowLeft") { e.preventDefault(); show(i - 1, true); }
        if (e.key === "Home") { e.preventDefault(); show(0, true); }
        if (e.key === "End") { e.preventDefault(); show(arts.length - 1, true); }
      });
    });
    var prev = m.querySelector("[data-m-prev]");
    var next = m.querySelector("[data-m-next]");
    if (prev) prev.addEventListener("click", function () { show(i - 1); });
    if (next) next.addEventListener("click", function () { show(i + 1); });
    show(0);
  }

  // Pause the hero animation while it is off screen
  var hero = document.querySelector(".hero-art");
  if (hero && "IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { hero.classList.toggle("paused", !en.isIntersecting); });
    }).observe(hero);
  }

  doc.classList.add("js-ready");
})();
