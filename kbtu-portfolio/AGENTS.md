# AGENTS.md

## Scope
Static trilingual (kk/ru/en) personal portfolio for a KBTU student. 7 HTML pages,
one CSS file, minimal vanilla JS, content in lang/*.json. Deploy: InfinityFree htdocs over HTTPS.
Out of scope: backend, database, login, analytics, trackers, ads, blog, chat, CV page, certificate scans.

## Stack and commands
- HTML5 semantic, plain CSS (mobile-first, CSS variables), vanilla JS as classic scripts loaded with <script src defer> (no ES modules, no bundler, no TypeScript).
- No package.json, bun.lock, vite/tsconfig, src/ folder, build step, framework, or CDN. Site root = index.html.
- Local run: `python -m http.server 8000` then open http://localhost:8000 (file:// breaks fetch).
- Key check (must pass): kk.json, ru.json, en.json have identical key sets.

## File structure
index.html kbtu.html subjects.html hobbies.html projects.html plans.html contact.html
css/style.css | js/i18n.js js/nav.js js/contact.js | lang/{kk,ru,en}.json
img/portrait.webp | icons/*.svg | README.md AGENTS.md LICENSES.md .gitignore

## Conventions
- All relative paths. UTF-8. `<html lang>` updated on language change.
- Text: `data-i18n="key"` (textContent); attributes: `data-i18n-attr="alt:key;aria-label:key"`.
- JSON keys flat, `page.section.item`. No HTML inside JSON.
- Default kk text stays in HTML as fallback; keep it in sync with kk.json.
- Language order: ?lang= (kk|ru|en only) -> localStorage["lang"] -> "kk". Wrap storage in try/catch.
- Use textContent/setAttribute only. Never innerHTML, eval, document.write.
- No inline <script>, <style>, or style="" (CSP: default-src 'self').
- External links: target="_blank" rel="noopener noreferrer".
- Identical header on every page: 7 nav links + KK|RU|EN switcher, aria-current="page", skip-link.
- Class names: BEM-lite (.card, .card__title). Indent 2 spaces.
- Icons: only copied SVGs from Lucide (ISC) with aria-hidden="true"; record in LICENSES.md.

## Content rules
- Facts only from BRIEF.md. Unknown content = visible marker `TODO-CONTENT: <key>`; never invent.
- Never include: phone, address, grades/GPA, certificates/documents, hackathon names/prizes,
  student lists, other people's photos or names.
- Email: nurlybeksultan24@gmail.com (HTML mailto only). GitHub: nurlybeksultan24-pixel.
- Privacy statement in 3 languages; must name localStorage (language choice only).
- No cookies, trackers, analytics, web fonts, external requests.

## Acceptance criteria (AC-01…17 summary)
1 Home content | 2 Nav has 7 links | 3 RU click sets lang="ru" | 4 KK switch without reload |
5 Language persists across pages | 6 KBTU/school/5 subjects | 7 Only confirmed achievements |
8 Project text + GitHub link | 9 noopener on external links | 10 Plans in 3 languages |
11 No phone/address on contact | 12 Privacy in 3 languages | 13 JSON failure -> default text |
14 No horizontal scroll at 320 px | 15 Full keyboard use + visible focus |
16 Form validation | 17 Form builds mailto.
Targets: Lighthouse mobile A11y >= 90, Perf >= 85; page total <= 150 KB; portrait <= 200 KB;
text contrast >= 4.5:1; tap targets >= 44x44 px.

## Do not
- Add secrets, FTP/hosting credentials, real commit email, .env files.
- Add npm packages, frameworks (React/Tailwind/Bootstrap), CDNs, Google Fonts, jQuery.
- Leave lorem ipsum, fake names, fake projects, fake dates. TODO-CONTENT markers are allowed
  only until content is filled; zero must remain before deploy (`grep -r TODO-CONTENT .`).
- Use innerHTML or inline handlers (onclick=).
- Modify requirement IDs or add features outside scope.

## Definition of done
All AC pass; key-set check passes; zero TODO-CONTENT; README documents run/deploy and AI usage.
