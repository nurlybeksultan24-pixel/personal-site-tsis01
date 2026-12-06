# Personal portfolio (kk / ru / en)

A plain static website: a trilingual (Kazakh, Russian, English) personal
portfolio for a KBTU student. Hand-written HTML, one CSS file and three small
vanilla JavaScript files. No framework, no build step, no packages, no CDN, no
web fonts, no analytics, no cookies.

## Structure

```
index.html        Home: portrait, about, links to projects and contact, summary cards
kbtu.html         KBTU, major and year, mentoring work, previous school
subjects.html     Five subject cards
hobbies.html      Hobbies and verified achievements
projects.html     Two project cards with GitHub links
plans.html        DevOps and future plans as a timeline
contact.html      GitHub, email, contact form, privacy section (#privacy)
css/style.css     All styles (mobile-first, CSS variables)
js/i18n.js        Language loading and switching
js/nav.js         Hamburger menu below 768 px, footer year
js/contact.js     Form validation, opens a mailto: link
lang/kk.json      Kazakh texts (default)
lang/ru.json      Russian texts
lang/en.json      English texts
img/portrait.webp Portrait (add it yourself, see below)
icons/*.svg       Four Lucide icons (ISC, see LICENSES.md)
tools/check.py    Self-check script (Python 3 standard library only)
AGENTS.md         Rules for AI coding agents working on this repository
LICENSES.md       Third-party licenses
```

## Run locally

The pages load `lang/*.json` with `fetch`, which does not work from `file://`.
Start a local server in the repository root:

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000 (on Windows the command may be `python -m http.server 8000`).

Run the self-check before every deploy:

```bash
python3 tools/check.py
```

## Edit the content

All visible text lives in `lang/kk.json`, `lang/ru.json` and `lang/en.json`.

1. Find the key, for example `index.hero.about`, in all three files.
2. Replace the value in each language. Plain text only: no HTML, no `<`.
3. Keep the same keys in all three files (the check script compares them).
4. Copy the new Kazakh text into the matching element in the HTML file too.
   The Kazakh text in the HTML is what visitors see if a JSON file cannot be
   loaded, so it must stay in sync with `kk.json`.
5. Project links are the `href` values of the `card__link` links in
   `projects.html`.

`python3 tools/check.py` reports any page whose Kazakh text no longer matches
`kk.json`, and any `TODO-CONTENT` marker left in HTML or JSON.

### Portrait

Add `img/portrait.webp` yourself: about 576 × 720 px (4:5), WebP, under 200 KB.

## Deploy to InfinityFree

1. Run `python3 tools/check.py` and make sure every line says PASS.
2. In the InfinityFree control panel, open the File Manager (or connect with an
   FTP client using the credentials shown in the panel; never store them in
   this repository).
3. Upload the site files into `htdocs/`, keeping the folder structure:
   the seven `.html` files, `css/`, `js/`, `lang/`, `img/`, `icons/`.
   `index.html` must be directly inside `htdocs/`.
   `README.md`, `AGENTS.md`, `LICENSES.md`, `tools/` and `.gitignore` do not
   need to be uploaded.
4. Turn on the free SSL certificate in the panel and open the site over
   `https://`.
5. Check the site in a browser: switch languages, reload, open another page
   (the language must persist), and check that Kazakh letters
   (ә ғ қ ң ө ұ ү һ і) display correctly.

## Language selection

`?lang=kk|ru|en` in the URL wins, then the choice saved in `localStorage`
(key `lang`), then Kazakh. Switching language does not reload the page.

## AI usage

AI tools were used to build this site: Bolt.new and Claude. The specification
prompt was written for these tools, and this version of the code was generated
with Claude Code (Anthropic's command-line coding agent, model Claude Opus 5.5).
The page structure, styles, scripts, interface translations and the check
script were generated and then reviewed. All personal facts (name, studies,
school, work, subjects, hobbies, achievements, projects, plans) come from the
owner's brief; the AI did not invent any.
