/* ==========================================================================
   Enduring Ventures · 基业长青
   site.js — 全站交互：导航 / 搜索 / 主题 / 进度 / 目录 / 筛选
   原生 JavaScript，无依赖，兼容 GitHub Pages 子路径
   ========================================================================== */
(function () {
  "use strict";

  var root = document.documentElement;
  var BASE = root.getAttribute("data-base") || "./";
  var page = root.getAttribute("data-page") || "";
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function $(sel, ctx) { return (ctx || document).querySelector(sel); }
  function $$(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }
  function url(p) { return BASE + String(p || "").replace(/^\/+/, ""); }
  function on(el, ev, fn) { if (el) el.addEventListener(ev, fn); }

  /* ---------- 1. 主题 ---------- */
  function initTheme() {
    var btn = $("[data-theme-toggle]");
    if (!btn) return;
    function apply(theme) {
      root.setAttribute("data-theme", theme);
      btn.setAttribute("aria-label", theme === "dark" ? "切换到浅色模式" : "切换到深色模式");
      btn.setAttribute("title", theme === "dark" ? "浅色模式" : "深色模式");
      var sun = $(".icon-sun", btn), moon = $(".icon-moon", btn);
      if (sun) sun.style.display = theme === "dark" ? "block" : "none";
      if (moon) moon.style.display = theme === "dark" ? "none" : "block";
    }
    var stored = null;
    try { stored = localStorage.getItem("ev-theme"); } catch (e) {}
    apply(stored === "dark" ? "dark" : "light");
    on(btn, "click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      apply(next);
      try { localStorage.setItem("ev-theme", next); } catch (e) {}
    });
  }

  /* ---------- 2. 页头 ---------- */
  function initHeader() {
    var header = $("#siteHeader");
    if (header) {
      var onScroll = function () {
        header.classList.toggle("is-scrolled", window.scrollY > 8);
      };
      onScroll();
      window.addEventListener("scroll", onScroll, { passive: true });
    }

    var menuBtn = $(".menu-btn");
    var mobileNav = $("#mobileNav");
    if (menuBtn && mobileNav) {
      var setOpen = function (open) {
        menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
        mobileNav.classList.toggle("is-open", open);
        document.body.classList.toggle("nav-open", open);
      };
      on(menuBtn, "click", function () {
        setOpen(menuBtn.getAttribute("aria-expanded") !== "true");
      });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && mobileNav.classList.contains("is-open")) {
          setOpen(false);
          menuBtn.focus();
        }
      });
      window.addEventListener("resize", function () {
        if (window.innerWidth > 1000 && mobileNav.classList.contains("is-open")) setOpen(false);
      });
    }

    $$(".sub-toggle").forEach(function (btn) {
      var sub = document.getElementById(btn.getAttribute("aria-controls"));
      if (!sub) return;
      on(btn, "click", function () {
        var open = btn.getAttribute("aria-expanded") !== "true";
        btn.setAttribute("aria-expanded", open ? "true" : "false");
        sub.classList.toggle("is-open", open);
        var caret = $(".sub-caret", btn);
        if (caret) caret.textContent = open ? "−" : "+";
      });
    });

    // 桌面下拉菜单支持点击展开（触屏与键盘）
    $$(".has-menu > a").forEach(function (link) {
      on(link, "click", function (e) {
        if (window.matchMedia("(hover: none)").matches) {
          var li = link.parentNode;
          if (!li.classList.contains("is-open")) {
            e.preventDefault();
            $$(".has-menu.is-open").forEach(function (other) { if (other !== li) other.classList.remove("is-open"); });
            li.classList.add("is-open");
          }
        }
      });
    });
    document.addEventListener("click", function (e) {
      if (!e.target.closest(".has-menu")) {
        $$(".has-menu.is-open").forEach(function (li) { li.classList.remove("is-open"); });
      }
    });
  }

  /* ---------- 3. 搜索 ---------- */
  function initSearch() {
    var index = window.EV_SEARCH || [];
    if (!index.length) return;

    var modal = document.createElement("div");
    modal.className = "search-modal";
    modal.setAttribute("role", "dialog");
    modal.setAttribute("aria-modal", "true");
    modal.setAttribute("aria-label", "站内搜索");
    modal.innerHTML =
      '<div class="search-panel">' +
        '<div class="search-field">' +
          '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="11" cy="11" r="7"></circle><path d="m16.5 16.5 4 4"></path></svg>' +
          '<input type="search" id="searchInput" placeholder="搜索行业、项目、指南或工具…" autocomplete="off" aria-label="搜索关键词">' +
          '<button class="search-close" type="button" aria-label="关闭搜索">ESC</button>' +
        '</div>' +
        '<div class="search-hint">' +
          '<span>热门：</span>' +
          '<button type="button" data-q="智能制造">智能制造</button>' +
          '<button type="button" data-q="养老">银发经济</button>' +
          '<button type="button" data-q="传承">代际传承</button>' +
          '<button type="button" data-q="现金流">现金流</button>' +
          '<button type="button" data-q="盈亏平衡">盈亏平衡</button>' +
        '</div>' +
        '<div class="search-results" id="searchResults"></div>' +
        '<div class="search-foot"><span>共收录 <b>' + index.length + '</b> 篇研究与工具</span><span>↑↓ 选择 · ↵ 打开</span></div>' +
      '</div>';
    document.body.appendChild(modal);

    var input = $("#searchInput", modal);
    var results = $("#searchResults", modal);
    var active = -1;
    var current = [];
    var lastFocus = null;

    function esc(s) {
      return String(s).replace(/[&<>"']/g, function (c) {
        return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
      });
    }
    function mark(text, q) {
      var safe = esc(text);
      if (!q) return safe;
      var terms = q.split(/\s+/).filter(Boolean).map(function (t) {
        return t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      });
      if (!terms.length) return safe;
      try {
        return safe.replace(new RegExp("(" + terms.join("|") + ")", "gi"), "<mark>$1</mark>");
      } catch (e) { return safe; }
    }
    function score(item, q) {
      if (!q) return 1;
      var t = (item.title || "").toLowerCase();
      var d = (item.desc || "").toLowerCase();
      var k = (item.cat || "") + " " + (item.keywords || "");
      k = k.toLowerCase();
      var terms = q.toLowerCase().split(/\s+/).filter(Boolean);
      var s = 0;
      terms.forEach(function (term) {
        if (t.indexOf(term) > -1) s += 8;
        if (k.indexOf(term) > -1) s += 4;
        if (d.indexOf(term) > -1) s += 2;
      });
      return s;
    }
    function render(q) {
      q = (q || "").trim();
      current = index
        .map(function (item) { return { item: item, s: score(item, q) }; })
        .filter(function (x) { return x.s > 0; })
        .sort(function (a, b) { return b.s - a.s; })
        .slice(0, 12)
        .map(function (x) { return x.item; });
      active = -1;
      if (!current.length) {
        results.innerHTML = '<div class="search-empty"><strong>没有找到匹配内容</strong>试试“制造”“养老”“现金流”或“商业模式”等关键词。</div>';
        return;
      }
      results.innerHTML = current.map(function (item, i) {
        return '<a class="search-result" href="' + url(item.url) + '" data-i="' + i + '">' +
          '<div class="meta">' + esc(item.cat || "研究") + '</div>' +
          '<h3>' + mark(item.title, q) + '</h3>' +
          '<p>' + mark(item.desc || "", q) + '</p></a>';
      }).join("");
      $$(".search-result", results).forEach(function (a) {
        a.addEventListener("mousemove", function () { setActive(Number(a.getAttribute("data-i"))); });
      });
    }
    function setActive(i) {
      active = i;
      $$(".search-result", results).forEach(function (a, idx) {
        a.classList.toggle("is-active", idx === i);
      });
      var el = $$(".search-result", results)[i];
      if (el) el.scrollIntoView({ block: "nearest" });
    }
    function open() {
      lastFocus = document.activeElement;
      modal.classList.add("is-open");
      document.body.classList.add("nav-open");
      render(input.value);
      setTimeout(function () { input.focus(); }, 30);
    }
    function close() {
      modal.classList.remove("is-open");
      document.body.classList.remove("nav-open");
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    }

    $$("[data-open-search]").forEach(function (b) { on(b, "click", open); });
    on($(".search-close", modal), "click", close);
    on(modal, "click", function (e) { if (e.target === modal) close(); });
    on(input, "input", function () { render(input.value); });
    $$(".search-hint button", modal).forEach(function (b) {
      on(b, "click", function () {
        input.value = b.getAttribute("data-q");
        render(input.value);
        input.focus();
      });
    });
    on(input, "keydown", function (e) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        if (current.length) setActive((active + 1) % current.length);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        if (current.length) setActive((active - 1 + current.length) % current.length);
      } else if (e.key === "Enter") {
        if (active > -1 && current[active]) {
          window.location.href = url(current[active].url);
        } else if (current[0]) {
          window.location.href = url(current[0].url);
        }
      } else if (e.key === "Escape") {
        close();
      }
    });
    document.addEventListener("keydown", function (e) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        open();
      } else if (e.key === "/" && !/input|textarea|select/i.test(document.activeElement.tagName)) {
        e.preventDefault();
        open();
      } else if (e.key === "Escape" && modal.classList.contains("is-open")) {
        close();
      }
    });
  }

  /* ---------- 4. 返回顶部 ---------- */
  function initBackTop() {
    var btn = document.createElement("button");
    btn.className = "back-top";
    btn.type = "button";
    btn.setAttribute("aria-label", "返回顶部");
    btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"></path></svg>';
    document.body.appendChild(btn);
    btn.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
    });
    var toggle = function () { btn.classList.toggle("is-visible", window.scrollY > 700); };
    window.addEventListener("scroll", toggle, { passive: true });
    toggle();
  }

  /* ---------- 5. 阅读进度与目录 ---------- */
  function initReading() {
    var rail = $(".progress-rail span");
    if (rail) {
      var body = $(".article-body") || $(".article-head");
      var update = function () {
        if (!body) return;
        var rect = body.getBoundingClientRect();
        var top = rect.top + window.scrollY;
        var total = body.offsetHeight - window.innerHeight * 0.5;
        var pct = ((window.scrollY - top + window.innerHeight * 0.35) / Math.max(total, 1)) * 100;
        rail.style.width = Math.max(0, Math.min(100, pct)) + "%";
      };
      window.addEventListener("scroll", update, { passive: true });
      window.addEventListener("resize", update);
      update();
    }

    var toc = $(".toc");
    if (!toc) return;
    var links = $$("a", toc);
    var heads = links.map(function (a) {
      return document.getElementById(a.getAttribute("href").replace(/^#/, ""));
    });
    var tocDone = $(".toc-progress b");
    if (!("IntersectionObserver" in window)) return;
    var visible = {};
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { visible[en.target.id] = en.isIntersecting; });
      var firstId = null;
      heads.forEach(function (h) { if (h && visible[h.id] && !firstId) firstId = h.id; });
      if (firstId) {
        links.forEach(function (a) { a.classList.toggle("is-active", a.getAttribute("href") === "#" + firstId); });
        if (tocDone) tocDone.textContent = String(parseInt(firstId.replace("s", ""), 10) || 0).padStart(2, "0");
      }
    }, { rootMargin: "-20% 0px -65% 0px" });
    heads.forEach(function (h) { if (h) io.observe(h); });

    if (tocDone) {
      var total = links.length;
      var progress = function () {
        var active = links.findIndex(function (a) { return a.classList.contains("is-active"); });
        tocDone.textContent = String(Math.max(1, active + 1)).padStart(2, "0") + " / " + String(total).padStart(2, "0");
      };
      window.addEventListener("scroll", progress, { passive: true });
      progress();
    }
  }

  /* ---------- 6. 列表筛选 ---------- */
  function initFilters() {
    $$("[data-filter-group]").forEach(function (group) {
      var targetSel = group.getAttribute("data-filter-group");
      var target = $(targetSel);
      if (!target) return;
      var cards = $$("[data-tags]", target);
      var empty = $(".filter-empty", group.parentNode) || $(".filter-empty", document);
      var count = $(".filter-count", group);
      var buttons = $$(".filter-btn", group);
      buttons.forEach(function (btn) {
        on(btn, "click", function () {
          buttons.forEach(function (b) { b.classList.remove("is-active"); });
          btn.classList.add("is-active");
          var f = btn.getAttribute("data-filter");
          var shown = 0;
          cards.forEach(function (card) {
            var tags = (card.getAttribute("data-tags") || "").split(",");
            var show = f === "all" || tags.indexOf(f) > -1;
            card.style.display = show ? "" : "none";
            if (show) shown++;
          });
          if (empty) empty.classList.toggle("is-visible", shown === 0);
          if (count) count.textContent = "显示 " + shown + " / " + cards.length;
        });
      });
    });
  }

  /* ---------- 7. 滚动显现 ---------- */
  function initReveal() {
    var items = $$(".reveal");
    if (!items.length) return;
    if (reduceMotion || !("IntersectionObserver" in window)) {
      items.forEach(function (el) { el.classList.add("is-in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add("is-in");
          io.unobserve(en.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    items.forEach(function (el, i) {
      el.style.transitionDelay = Math.min(i % 4, 3) * 60 + "ms";
      io.observe(el);
    });
  }

  /* ---------- 8. 小工具 ---------- */
  function initMisc() {
    $$("[data-copy-link]").forEach(function (btn) {
      on(btn, "click", function () {
        var done = function () {
          var old = btn.getAttribute("data-label") || btn.textContent;
          btn.setAttribute("data-label", old);
          btn.textContent = "链接已复制";
          setTimeout(function () { btn.textContent = old; }, 1800);
        };
        if (navigator.clipboard && window.isSecureContext) {
          navigator.clipboard.writeText(window.location.href).then(done, function () {});
        } else {
          var ta = document.createElement("textarea");
          ta.value = window.location.href;
          ta.style.position = "fixed";
          ta.style.opacity = "0";
          document.body.appendChild(ta);
          ta.select();
          try { document.execCommand("copy"); done(); } catch (e) {}
          document.body.removeChild(ta);
        }
      });
    });
    $$("[data-print]").forEach(function (btn) { on(btn, "click", function () { window.print(); }); });

    // 年份
    $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
  }

  function boot() {
    initTheme();
    initHeader();
    initSearch();
    initBackTop();
    initReading();
    initFilters();
    initReveal();
    initMisc();
    root.classList.add("js-ready");
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();