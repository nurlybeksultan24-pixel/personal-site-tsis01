/* i18n: loads lang/<code>.json and applies it with textContent/setAttribute only.
   Order: ?lang= (kk|ru|en) -> localStorage["lang"] -> "kk".
   The Kazakh text already in the HTML is the fallback if a file cannot be loaded. */
(function () {
  "use strict";

  var SUPPORTED = ["kk", "ru", "en"];
  var DEFAULT_LANG = "kk";
  var STORAGE_KEY = "lang";
  /* Hard-coded on purpose: shown when a language file cannot be loaded. */
  var LOAD_ERROR = "Тіл файлы жүктелмеді, сондықтан мәтін қазақ тілінде көрсетілді.";
  /* Only these attributes may be set from JSON (never href, src or on*). */
  var ALLOWED_ATTRS = ["alt", "aria-label", "title", "placeholder"];

  var cache = {};
  var defaults = {};
  var current = DEFAULT_LANG;
  var dict = null;

  function isSupported(code) {
    return SUPPORTED.indexOf(code) !== -1;
  }

  function langFromQuery() {
    try {
      var code = new URLSearchParams(window.location.search).get("lang");
      return isSupported(code) ? code : null;
    } catch (e) {
      return null;
    }
  }

  function langFromStorage() {
    try {
      var code = window.localStorage.getItem(STORAGE_KEY);
      return isSupported(code) ? code : null;
    } catch (e) {
      return null;
    }
  }

  function saveLang(code) {
    try {
      window.localStorage.setItem(STORAGE_KEY, code);
    } catch (e) {
      /* Storage blocked: the choice simply is not remembered. */
    }
  }

  function setUrlLang(code) {
    try {
      var url = new URL(window.location.href);
      url.searchParams.set("lang", code);
      window.history.replaceState(null, "", url.pathname + url.search + url.hash);
    } catch (e) {
      /* Old browser or file:// - ignore. */
    }
  }

  function parseAttrSpec(spec) {
    var pairs = [];
    (spec || "").split(";").forEach(function (part) {
      var i = part.indexOf(":");
      if (i < 1) return;
      var attr = part.slice(0, i).trim();
      var key = part.slice(i + 1).trim();
      if (key && ALLOWED_ATTRS.indexOf(attr) !== -1) pairs.push([attr, key]);
    });
    return pairs;
  }

  function pageKey(suffix) {
    var page = document.body.getAttribute("data-page") || "index";
    return "meta." + page + "." + suffix;
  }

  /* Remember the Kazakh fallback text written in the HTML, keyed by JSON key. */
  function captureDefaults() {
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var key = el.getAttribute("data-i18n");
      if (!(key in defaults)) defaults[key] = el.textContent.trim();
    });
    document.querySelectorAll("[data-i18n-attr]").forEach(function (el) {
      parseAttrSpec(el.getAttribute("data-i18n-attr")).forEach(function (p) {
        if (!(p[1] in defaults)) defaults[p[1]] = el.getAttribute(p[0]) || "";
      });
    });
    defaults[pageKey("title")] = document.title;
    var meta = document.querySelector('meta[name="description"]');
    if (meta) defaults[pageKey("description")] = meta.getAttribute("content") || "";
  }

  function t(key) {
    if (dict && typeof dict[key] === "string") return dict[key];
    return key in defaults ? defaults[key] : "";
  }

  function render() {
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var value = t(el.getAttribute("data-i18n"));
      if (value) el.textContent = value;
    });
    document.querySelectorAll("[data-i18n-attr]").forEach(function (el) {
      parseAttrSpec(el.getAttribute("data-i18n-attr")).forEach(function (p) {
        var value = t(p[1]);
        if (value) el.setAttribute(p[0], value);
      });
    });
    var title = t(pageKey("title"));
    if (title) document.title = title;
    var meta = document.querySelector('meta[name="description"]');
    var desc = t(pageKey("description"));
    if (meta && desc) meta.setAttribute("content", desc);

    document.documentElement.setAttribute("lang", current);
    document.querySelectorAll("[data-lang]").forEach(function (btn) {
      btn.setAttribute("aria-pressed", btn.getAttribute("data-lang") === current ? "true" : "false");
    });
    document.dispatchEvent(new CustomEvent("i18n:change", { detail: { lang: current } }));
  }

  function showStatus(text) {
    var box = document.getElementById("i18n-status");
    if (box) box.textContent = text;
  }

  function load(code) {
    if (cache[code]) return Promise.resolve(cache[code]);
    return fetch("lang/" + code + ".json", { credentials: "same-origin" })
      .then(function (res) {
        if (!res.ok) throw new Error("HTTP " + res.status);
        return res.json();
      })
      .then(function (data) {
        if (!data || typeof data !== "object") throw new Error("Bad JSON");
        cache[code] = data;
        return data;
      });
  }

  function setLanguage(code, remember) {
    if (!isSupported(code)) code = DEFAULT_LANG;
    return load(code)
      .then(function (data) {
        dict = data;
        current = code;
        showStatus("");
        render();
        if (remember) {
          saveLang(code);
          setUrlLang(code);
        }
      })
      .catch(function () {
        /* Keep (or restore) the Kazakh text from the HTML. */
        dict = null;
        current = DEFAULT_LANG;
        render();
        showStatus(LOAD_ERROR);
      });
  }

  function init() {
    captureDefaults();
    var fromQuery = langFromQuery();
    var code = fromQuery || langFromStorage() || DEFAULT_LANG;
    if (fromQuery) saveLang(fromQuery);

    document.querySelectorAll("[data-lang]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var next = btn.getAttribute("data-lang");
        if (next !== current || !dict) setLanguage(next, true);
      });
    });

    setLanguage(code, false);
  }

  window.SiteI18n = {
    t: t,
    lang: function () {
      return current;
    }
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
