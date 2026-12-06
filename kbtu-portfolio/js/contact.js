/* Contact form: validates, then opens the visitor's email app with a mailto: link.
   Nothing is sent to a server or stored. Texts come from the JSON files
   (via SiteI18n) with the Kazakh text in the HTML as fallback. */
(function () {
  "use strict";

  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  function text(key) {
    if (window.SiteI18n) {
      var value = window.SiteI18n.t(key);
      if (value) return value;
    }
    var el = document.querySelector('.msgs [data-i18n="' + key + '"]');
    return el ? el.textContent.trim() : "";
  }

  /* Builds the mailto: URL. Pure function, exposed for testing. */
  function buildMailto(address, name, email, message) {
    var subject = text("contact.form.subject") + " — " + name;
    var body =
      text("contact.form.bodyName") + ": " + name + "\n" +
      text("contact.form.bodyEmail") + ": " + email + "\n\n" +
      message;
    return "mailto:" + address +
      "?subject=" + encodeURIComponent(subject) +
      "&body=" + encodeURIComponent(body);
  }

  /* Error elements carry data-i18n while shown, so a language switch re-translates them. */
  function setMessage(el, key) {
    if (!el) return;
    if (key) {
      el.setAttribute("data-i18n", key);
      el.textContent = text(key);
    } else {
      el.removeAttribute("data-i18n");
      el.textContent = "";
    }
  }

  function init() {
    var form = document.getElementById("contact-form");
    if (!form) return;
    form.noValidate = true;

    var fields = {
      name: form.elements.namedItem("name"),
      email: form.elements.namedItem("email"),
      message: form.elements.namedItem("message")
    };
    var status = document.getElementById("form-status");

    function check(name) {
      var input = fields[name];
      var value = input.value.trim();
      var key = null;
      if (name === "name") {
        if (!value) key = "contact.error.nameRequired";
        else if (value.length > 80) key = "contact.error.nameLength";
      } else if (name === "email") {
        if (!value) key = "contact.error.emailRequired";
        else if (value.length > 254 || !EMAIL_RE.test(value)) key = "contact.error.emailInvalid";
      } else if (name === "message") {
        if (!value) key = "contact.error.messageRequired";
        else if (value.length > 1000) key = "contact.error.messageLength";
      }
      setMessage(document.getElementById(name + "-error"), key);
      if (key) input.setAttribute("aria-invalid", "true");
      else input.removeAttribute("aria-invalid");
      return !key;
    }

    Object.keys(fields).forEach(function (name) {
      fields[name].addEventListener("blur", function () {
        if (fields[name].value.trim() || fields[name].hasAttribute("aria-invalid")) check(name);
      });
      fields[name].addEventListener("input", function () {
        if (fields[name].hasAttribute("aria-invalid")) check(name);
      });
    });

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var firstInvalid = null;
      Object.keys(fields).forEach(function (name) {
        if (!check(name) && !firstInvalid) firstInvalid = fields[name];
      });

      if (firstInvalid) {
        setMessage(status, "contact.form.hasErrors");
        firstInvalid.focus();
        return;
      }

      window.location.href = buildMailto(
        form.getAttribute("data-mailto") || "",
        fields.name.value.trim(),
        fields.email.value.trim(),
        fields.message.value.trim()
      );
      setMessage(status, "contact.form.opened");
    });
  }

  window.ContactForm = { buildMailto: buildMailto };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
