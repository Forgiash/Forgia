/* Forgia site — navigation, copy buttons, tabs, reveal, language redirects */
(function () {
  "use strict";

  var LANGS = ["it", "en", "fr", "es"];
  var pageLang = (document.documentElement.lang || "it").toLowerCase();
  if (LANGS.indexOf(pageLang) === -1) pageLang = "it";

  /* Old links such as ?lang=en still work: jump to the localized page. */
  function forwardLangQuery() {
    var requested;
    try {
      requested = new URLSearchParams(window.location.search).get("lang");
    } catch (e) { return; }
    if (!requested || LANGS.indexOf(requested) === -1 || requested === pageLang) return;
    var alt = document.querySelector('link[rel="alternate"][hreflang="' + requested + '"]');
    if (!alt || !alt.href) return;
    var target = new URL(alt.href);
    window.location.replace(target.pathname + (window.location.hash || ""));
  }

  /* The language chosen in the menu is remembered: the home (/) opens in that language next time */
  function setupLangChoice() {
    document.addEventListener("click", function (e) {
      var link = e.target.closest ? e.target.closest(".site-header a[hreflang], .site-footer a[hreflang]") : null;
      if (!link || LANGS.indexOf(link.hreflang) === -1) return;
      try { localStorage.setItem("forgia-lang", link.hreflang); } catch (err) { /* storage not available */ }
    });
  }

  function setupNav() {
    var toggle = document.querySelector(".nav-toggle");
    var links = document.querySelector(".nav-links");
    if (!toggle || !links) return;

    function close() {
      links.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
    }

    toggle.addEventListener("click", function () {
      var open = links.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    links.querySelectorAll("a").forEach(function (a) { a.addEventListener("click", close); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
    document.addEventListener("click", function (e) {
      if (!links.contains(e.target) && !toggle.contains(e.target)) close();
    });
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).then(function () { return true; }).catch(fallback);
    }
    return Promise.resolve(fallback());

    function fallback() {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.top = "-1000px";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      var ok = false;
      try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
      ta.remove();
      return ok;
    }
  }

  function setupCopy() {
    document.querySelectorAll("[data-copy]").forEach(function (btn) {
      var label = btn.textContent;
      btn.addEventListener("click", function () {
        var target = document.querySelector(btn.getAttribute("data-copy"));
        if (!target) return;
        copyText(target.innerText).then(function (ok) {
          btn.textContent = ok
            ? (btn.dataset.copied || label)
            : (btn.dataset.copyFail || label);
          btn.classList.toggle("is-copied", ok);
          window.setTimeout(function () {
            btn.textContent = label;
            btn.classList.remove("is-copied");
          }, 1900);
        });
      });
    });
  }

  function setupTabs() {
    document.querySelectorAll("[data-tabs]").forEach(function (group) {
      var buttons = group.querySelectorAll("[data-tab]");
      var scope = group.closest("section") || document;
      var panels = Array.prototype.filter.call(scope.querySelectorAll("[data-panel]"), function (p) {
        return p.closest("[data-tabs]") === null;
      });
      buttons.forEach(function (btn) {
        btn.addEventListener("click", function () {
          var name = btn.getAttribute("data-tab");
          buttons.forEach(function (b) {
            var on = b === btn;
            b.classList.toggle("is-active", on);
            b.setAttribute("aria-selected", on ? "true" : "false");
          });
          panels.forEach(function (p) {
            p.hidden = p.getAttribute("data-panel") !== name;
          });
        });
      });
    });
  }

  function setupVideoSubtitles() {
    var langs = ["it", "en", "fr", "es"];
    var siteLang = (document.documentElement.lang || "it").toLowerCase();
    var initial = langs.indexOf(siteLang) !== -1 ? siteLang : "en";

    document.querySelectorAll(".video-wrap").forEach(function (wrap) {
      var video = wrap.querySelector("video");
      var select = wrap.querySelector(".video-sub-select");
      if (!video || !select || !video.textTracks) return;

      function apply(lang) {
        for (var i = 0; i < video.textTracks.length; i++) {
          var t = video.textTracks[i];
          var on = lang !== "off" && (t.language || t.srclang) === lang;
          t.mode = on ? "showing" : "disabled";
        }
      }

      select.value = initial;
      apply(initial);
      select.addEventListener("change", function () { apply(select.value); });
      video.addEventListener("loadedmetadata", function () { apply(select.value); });
    });
  }

  /* Sentences of a .vtt file, in order */
  function vttSentences(text) {
    var box = document.createElement("textarea"); /* decodes &amp; and the like */
    return text.replace(/\r/g, "").trim().split(/\n\n+/).filter(function (cue) {
      return cue.indexOf("-->") !== -1;
    }).map(function (cue) {
      var lines = cue.split("\n");
      var time = lines.findIndex(function (l) { return l.indexOf("-->") !== -1; });
      box.innerHTML = lines.slice(time + 1).join(" ").replace(/</g, "&lt;");
      return box.value.replace(/\s+/g, " ").trim();
    });
  }

  /* Page of one video: the times of the transcript move the player, the subtitle menu changes its language */
  function setupTranscript() {
    var video = document.getElementById("video");
    var list = document.querySelector(".vid-lines");
    var select = document.getElementById("videoSubs");
    if (!video || !video.play || !list) return;

    var sentences = Array.prototype.slice.call(list.querySelectorAll("li > span"));
    var texts = {};
    texts[pageLang] = sentences.map(function (el) { return el.textContent; });

    function show(lang) {
      if (!texts[lang] || texts[lang].length !== sentences.length) return;
      sentences.forEach(function (el, i) { el.textContent = texts[lang][i]; });
      list.lang = lang;
    }

    if (select) {
      select.addEventListener("change", function () {
        /* without subtitles the transcript goes back to the language of the page */
        var lang = select.value === "off" ? pageLang : select.value;
        if (texts[lang]) { show(lang); return; }
        var track = video.querySelector('track[srclang="' + lang + '"]');
        if (!track) return;
        fetch(track.src).then(function (r) {
          if (!r.ok) throw new Error(String(r.status));
          return r.text();
        }).then(function (text) {
          texts[lang] = vttSentences(text);
          var now = select.value === "off" ? pageLang : select.value;
          if (now === lang) show(lang);
        }).catch(function () { /* the transcript stays as it is */ });
      });
    }

    document.querySelectorAll("[data-seek]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        video.currentTime = Number(btn.getAttribute("data-seek"));
        video.scrollIntoView({ block: "center" });
        var started = video.play();
        if (started && started.catch) started.catch(function () { /* the visitor presses play */ });
      });
    });
  }

  /* Video page: the index and the cards open one shared player, and #epNN links open it too. */
  function setupEpisodes() {
    var dialog = document.getElementById("epPlayer");
    var cards = Array.prototype.slice.call(document.querySelectorAll(".ep-card"));
    if (!dialog || !dialog.showModal || !cards.length) return;
    var video = dialog.querySelector("video");
    var steps = dialog.querySelectorAll("[data-ep-step]");
    var trackNames = { en: "English", it: "Italiano", fr: "Français", es: "Español" };
    var current = -1;
    var pushed = false; /* true when opening the player added a history entry */

    function indexOf(hash) {
      return cards.findIndex(function (c) { return "#" + c.id === hash; });
    }

    function show(i, play) {
      var card = cards[i];
      var link = card.querySelector("h3 a");
      var file = link.getAttribute("data-video");
      current = i;
      document.getElementById("epPlayerTitle").textContent = link.textContent;
      document.getElementById("epPlayerMeta").textContent =
        card.querySelector(".ep-card-meta > span").textContent + " · " + card.querySelector(".ep-card-time").textContent;
      var text = document.getElementById("epPlayerText");
      text.textContent = "";
      Array.prototype.forEach.call(card.querySelector(".ep-card-more").children, function (el) {
        text.appendChild(el.cloneNode(true));
      });
      steps[0].disabled = i === 0;
      steps[1].disabled = i === cards.length - 1;

      video.textContent = "";
      Object.keys(trackNames).forEach(function (code) {
        var track = document.createElement("track");
        track.kind = "subtitles";
        track.srclang = code;
        track.label = trackNames[code];
        track.src = file.replace(/\.mp4$/, "." + code + ".vtt");
        video.appendChild(track);
      });
      video.poster = card.querySelector("img").src;
      video.src = file;
      if (!dialog.open) {
        dialog.showModal();
        document.documentElement.classList.add("has-player");
      }
      dialog.scrollTop = 0;
      if (play) {
        var started = video.play();
        if (started && started.catch) started.catch(function () { /* the visitor presses play */ });
      }
    }

    function open(i) {
      history.pushState(null, "", "#" + cards[i].id);
      pushed = true;
      show(i, true);
    }

    function onClick(link, i) {
      link.addEventListener("click", function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        open(i);
      });
    }

    cards.forEach(function (card, i) { onClick(card.querySelector("h3 a"), i); });
    document.querySelectorAll(".ep-index a").forEach(function (link) {
      var i = indexOf(link.getAttribute("href"));
      if (i !== -1) onClick(link, i);
    });

    steps.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var i = current + Number(btn.getAttribute("data-ep-step"));
        if (!cards[i]) return;
        history.replaceState(null, "", "#" + cards[i].id);
        show(i, true);
      });
    });

    dialog.querySelector("[data-ep-close]").addEventListener("click", function () { dialog.close(); });
    dialog.addEventListener("click", function (e) {
      if (e.target !== dialog) return;
      var box = dialog.getBoundingClientRect();
      var inside = e.clientX >= box.left && e.clientX <= box.right && e.clientY >= box.top && e.clientY <= box.bottom;
      if (!inside) dialog.close();
    });
    dialog.addEventListener("close", function () {
      video.pause();
      video.removeAttribute("src");
      video.load();
      document.documentElement.classList.remove("has-player");
      if (pushed) {
        pushed = false;
        history.back();
      } else if (indexOf(window.location.hash) !== -1) {
        history.replaceState(null, "", window.location.pathname + window.location.search);
      }
    });

    window.addEventListener("popstate", function () {
      var i = indexOf(window.location.hash);
      if (i !== -1) {
        show(i, false);
      } else if (dialog.open) {
        pushed = false;
        dialog.close();
      }
    });

    var first = indexOf(window.location.hash);
    if (first !== -1) show(first, false);
  }

  function setupReveal() {
    var items = document.querySelectorAll(".reveal");
    if (!items.length) return;
    if (!("IntersectionObserver" in window) || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      items.forEach(function (el) { el.classList.add("is-in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    items.forEach(function (el) { io.observe(el); });
  }

  function setupYear() {
    document.querySelectorAll("[data-year]").forEach(function (el) {
      el.textContent = String(new Date().getFullYear());
    });
  }

  /* registration and deletion forms (registrati / privacy): one JSON POST to Formspree, only on submit */
  function setupRegForms() {
    var EMAIL = /^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+$/;
    document.querySelectorAll("form.reg-form:not(.report-form)").forEach(function (form) {
      function show(which) {
        form.querySelectorAll(".reg-msg").forEach(function (m) { m.hidden = m.getAttribute("data-msg") !== which; });
      }
      form.addEventListener("submit", function (ev) {
        ev.preventDefault();
        var email = (form.elements.email.value || "").trim();
        if (!EMAIL.test(email)) { show("email"); form.elements.email.focus(); return; }
        var consent = form.elements.consent;
        if (consent && !consent.checked) { show("consent"); consent.focus(); return; }
        var request = form.getAttribute("data-request") || "register";
        var now = new Date().toISOString();
        var data = { email: email, language: pageLang, request: request, source: "site", _gotcha: form.elements._gotcha.value };
        if (request === "register") {
          data.name = (form.elements.name.value || "").trim();
          data.company = (form.elements.company.value || "").trim();
          data.consent = "yes";
          data.consent_at = now;
          data._subject = "Forgia: nuova registrazione (sito)";
        } else {
          data.requested_at = now;
          data._subject = "Forgia: richiesta di cancellazione (sito)";
        }
        var btn = form.querySelector("button[type=submit]");
        if (btn) btn.disabled = true;
        show("");
        fetch(form.getAttribute("action"), {
          method: "POST",
          headers: { "Content-Type": "application/json", Accept: "application/json" },
          body: JSON.stringify(data)
        }).then(function (r) {
          if (!r.ok) throw new Error(String(r.status));
          show("ok");
          form.querySelectorAll("input").forEach(function (i) { if (i.type === "checkbox") i.checked = false; else i.value = ""; });
        }).catch(function () {
          show("error");
        }).then(function () {
          if (btn) btn.disabled = false;
        });
      });
    });
  }

  /* report form (segnala): one JSON POST to Formspree, only on submit. ?type=idea and ?v=1.2.3 fill in the form. */
  function setupReportForm() {
    var form = document.querySelector("form.report-form");
    if (!form) return;
    var EMAIL = /^[^@\s,;<>]+@[^@\s,;<>]+\.[^@\s,;<>]+$/;
    var fields = form.elements;
    var btn = form.querySelector("button[type=submit]");

    var params = new URLSearchParams(window.location.search);
    if (params.get("type") === "idea") fields.type.value = "idea";
    if (/^[0-9A-Za-z.+-]{1,40}$/.test(params.get("v") || "")) fields.version.value = params.get("v");

    function show(which) {
      form.querySelectorAll(".reg-msg").forEach(function (m) { m.hidden = m.getAttribute("data-msg") !== which; });
      fields.message.setAttribute("aria-invalid", which === "message" ? "true" : "false");
      fields.email.setAttribute("aria-invalid", which === "email" ? "true" : "false");
    }

    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var message = fields.message.value.trim();
      var email = fields.email.value.trim();
      if (!message) { show("message"); fields.message.focus(); return; }
      if (email && !EMAIL.test(email)) { show("email"); fields.email.focus(); return; }
      var idea = fields.type.value === "idea";
      var data = {
        request: "report",
        type: idea ? "miglioramento" : "problema",
        message: message,
        version: fields.version.value.trim() || "non indicata",
        language: pageLang,
        source: "site",
        sent_at: new Date().toISOString(),
        _subject: idea ? "Forgia: proposta di miglioramento (sito)" : "Forgia: segnalazione di un problema (sito)",
        _gotcha: fields._gotcha.value
      };
      if (email) data.email = email;
      btn.disabled = true;
      show("");
      fetch(form.getAttribute("action"), {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify(data)
      }).then(function (r) {
        if (!r.ok) throw new Error(String(r.status));
        form.reset();
        show("ok");
      }).catch(function () {
        show("error"); /* the text stays in the form */
      }).then(function () {
        btn.disabled = false;
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    forwardLangQuery();
    setupLangChoice();
    setupNav();
    setupCopy();
    setupTabs();
    setupVideoSubtitles();
    setupTranscript();
    setupEpisodes();
    setupReveal();
    setupYear();
    setupRegForms();
    setupReportForm();
  });
})();
