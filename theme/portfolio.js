// Portfolio chrome for mdBook: shared top bar, home page tracks, breadcrumbs,
// previous/next cards and footer. Matches https://ramdev.wtf
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var label = function (a) { return a.textContent.replace(/^\s*[\d.]+\s*/, "").trim(); };

  /* ---------- Top bar: wordmark, Portfolio link, Get in touch dropdown ---------- */
  var title = $("#menu-bar .menu-title");
  if (title) {
    title.innerHTML = '<a class="mp-mark" href="/" title="Ramdev C M, portfolio"><span>Ramdev C M</span></a><a class="mp-crumb-home" href="' + (typeof path_to_root === "string" ? path_to_root : "") + 'index.html">Notes</a>';
  }
  var right = $("#menu-bar .right-buttons");
  if (right && !$(".mp-touch", right)) {
    var d = document.createElement("details");
    d.className = "mp-touch";
    d.innerHTML =
      '<summary>Get in touch <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 6l4 4 4-4"/></svg></summary>' +
      '<div class="mp-menu">' +
      '<a href="/Ramdev_CM_Resume.pdf" download><i>CV</i><span><b>Resume</b><small>Download PDF</small></span></a>' +
      '<a href="https://linkedin.com/in/ramdevcm"><i>in</i><span><b>LinkedIn</b><small>linkedin.com/in/ramdevcm</small></span></a>' +
      '<a href="https://github.com/ramdevcm"><i>gh</i><span><b>GitHub</b><small>github.com/ramdevcm</small></span></a>' +
      '<a href="/"><i>rcm</i><span><b>Portfolio</b><small>ramdev.wtf</small></span></a>' +
      "</div>";
    right.appendChild(d);
    document.addEventListener("click", function (e) { if (d.open && !d.contains(e.target)) d.open = false; });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && d.open) { d.open = false; $("summary", d).focus(); } });
  }

  /* ---------- Table of contents, read from the sidebar ---------- */
  var toc = $("#sidebar ol.chapter") || $(".sidebar ol.chapter");
  var parts = [];           // [{name, tracks:[{a, kids:[a...]}]}]
  if (toc) {
    var cur = null;
    $$(":scope > li", toc).forEach(function (li) {
      if (li.classList.contains("part-title")) { cur = { name: li.textContent.trim(), tracks: [] }; parts.push(cur); return; }
      if (!li.classList.contains("chapter-item") || li.classList.contains("affix")) return;
      var a = $(":scope > a, :scope > span > a", li);
      if (!a || !cur) return;
      var next = li.nextElementSibling, kids = [];
      // mdBook puts a chapter's children in the following <li> holding an <ol class="section">
      var sec = $(":scope > ol.section", li) || (next && !next.classList.contains("chapter-item") ? $("ol.section", next) : null);
      if (sec) kids = $$("a", sec);
      cur.tracks.push({ a: a, kids: kids });
    });
  }
  var tracks = parts.filter(function (p) { return p.name !== "Overview"; });
  var allPages = $$("a", toc || document.createElement("ol")).filter(function (a) { return a.getAttribute("href"); });

  /* ---------- Home page ---------- */
  var home = $("#mp-home");
  if (home) {
    document.documentElement.classList.add("mp-is-home");
    var h1 = $(".content main > h1");
    if (h1) h1.classList.add("mp-hidden");
    var blurbs = {
      "Operating Systems": "Kernel, system calls, processes and threads: what the OS does between your code and the hardware.",
      "Linux": "Boot sequence, the networking stack from OSI to TLS, and the tools to troubleshoot it.",
      "Site Reliability Engineering": "The SRE toolbox, starting with virtualization.",
      "Kubernetes": "Cluster architecture, kube-proxy, service-to-service traffic and admission control.",
      "AWS": "What physically happens to your bytes in S3, Aurora and MSK, and what that means for design."
    };
    var nTracks = 0, nChapters = 0;
    var html = tracks.map(function (p) {
      return p.tracks.map(function (t) {
        nTracks++;
        var name = label(t.a), kids = t.kids;
        nChapters += 1 + kids.length;
        var list = kids.slice(0, 6).map(function (k) { return '<li><a href="' + esc(k.href) + '">' + esc(label(k)) + "</a></li>"; }).join("");
        var more = kids.length > 6 ? '<li class="mp-more">+' + (kids.length - 6) + " more</li>" : "";
        return '<article class="mp-track"><p class="mp-tag"><span>' + esc(p.name) + "</span><span>" + (kids.length + 1) + " chapters</span></p>" +
          '<h3><a href="' + esc(t.a.href) + '">' + esc(name) + "</a></h3>" +
          "<p>" + esc(blurbs[name] || "") + "</p>" + (list ? "<ul>" + list + more + "</ul>" : "") +
          '<a class="mp-go" href="' + esc(t.a.href) + '">Open track →</a></article>';
      }).join("");
    }).join("");
    var tEl = $("#mp-tracks");
    if (tEl) tEl.innerHTML = html;
    var sEl = $("#mp-stats");
    if (sEl) sEl.innerHTML =
      "<div><b>" + nTracks + "</b><p>tracks, from the kernel up to the cloud</p></div>" +
      "<div><b>" + nChapters + "</b><p>chapters, each with its own diagrams</p></div>" +
      "<div><b>MIT</b><p>open source: fork it, fix it, add to it</p></div>";
  }

  /* ---------- Reading pages: breadcrumb, prev/next cards ---------- */
  var main = $(".content main");
  var active = $("a.active", toc || document);
  if (main && !home && active) {
    var trail = [], li = active.closest("li");
    // walk up through nested sections to find parent chapters
    var ol = active.closest("ol.section");
    while (ol) {
      var holder = ol.closest("li");
      var parentLi = holder && holder.previousElementSibling;
      var pa = parentLi && ($(":scope > a", parentLi) || $("a", parentLi));
      if (pa) trail.unshift(pa);
      ol = holder ? holder.parentElement.closest("ol.section") : null;
    }
    var partLi = li;
    while (partLi && !(partLi.classList && partLi.classList.contains("part-title"))) {
      partLi = partLi.previousElementSibling || (partLi.parentElement && partLi.parentElement.closest("li"));
    }
    var crumbs = (partLi ? ["<span>" + esc(partLi.textContent.trim()) + "</span>"] : [])
      .concat(trail.map(function (a) { return '<a href="' + esc(a.href) + '">' + esc(label(a)) + "</a>"; }));
    if (crumbs.length) {
      var c = document.createElement("p");
      c.className = "mp-crumbs";
      c.innerHTML = crumbs.join('<i aria-hidden="true">›</i>');
      main.insertBefore(c, main.firstChild);
    }
    var idx = allPages.indexOf(active);
    var prev = allPages[idx - 1], next = allPages[idx + 1];
    var card = function (a, dir) {
      if (!a) return "<span></span>";
      return '<a class="mp-pn-' + dir + '" href="' + esc(a.href) + '"><small>' + (dir === "prev" ? "← Previous" : "Next →") + "</small><b>" + esc(label(a)) + "</b></a>";
    };
    var pn = document.createElement("nav");
    pn.className = "mp-pn";
    pn.setAttribute("aria-label", "Previous and next chapter");
    pn.innerHTML = card(prev, "prev") + card(next, "next");
    main.appendChild(pn);
  }

  /* ---------- Footer ---------- */
  if (main) {
    var f = document.createElement("footer");
    f.className = "mp-foot";
    f.innerHTML = '<span>© ' + new Date().getFullYear() + ' Ramdev C M · Notes licensed MIT</span><span><a href="/">ramdev.wtf</a><a href="https://github.com/ramdevcm/mypreps">Edit on GitHub</a><a href="https://linkedin.com/in/ramdevcm">LinkedIn</a></span>';
    main.appendChild(f);
  }
})();
