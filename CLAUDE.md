# communication-handbook

A Ukrainian course on communication and public speaking for a very withdrawn beginner. Same architecture as `malyna2/dotnet-handbook`: Markdown sources compiled by `build_site.py` into `main.md` and `site/content.js`; the reader in `site/` is vanilla JS with no build step and no dependencies, and GitHub Pages publishes `site/` from `.github/workflows/pages.yml`.

## Sources

- `pages/00-start.md` is the home page (the route); `pages/99-whats-new.md` is What's New; `pages/_aliases.json` maps old slugs to new ones.
- `modules/NN-*.md`: one file per module, titled `# Модуль N: …`. `practice/NN-*.md`: Module 9's kit, titled `# Практика: …`. Files starting with `_` are ignored.
- Slugs and heading ids are Latin transliterations of the Ukrainian title (`TRANSLIT` in `build_site.py`, the same table in `site/app.js`). Link a module by its slug: `[Модуль 0: Фундамент](#modul-0-fundament)`. Module section names repeat across modules, so never link to a section of another module.
- Renaming a module changes its slug: add the old slug to `pages/_aliases.json`.
- After any edit run `python3 build_site.py`, `python3 verify/check_links.py` and `node --test verify/site/*.test.cjs`, and commit the regenerated `main.md` and `site/content.js` with the source.

## Progress sync (Supabase)

- Supabase project `communication-handbook-sync` (ref `fhzqgofbwdhqlilblxqw`, eu-central-1); config in `site/sync-config.js` (public URL + publishable key, never `service_role`); schema in `supabase/schema.sql`; `.github/workflows/supabase-keepalive.yml` pings it every 3 days so the free project does not pause. A schema change needs a migration on the live project.

## Module format (enforced by `verify/site/content.test.cjs`)

`## Навіщо це потрібно` · `## Теорія` (1–2 screens) · `## Типові помилки` · `## Вправи` (three levels, real people, rising difficulty) · `## Критерій виконання` (countable, written down) · `## Джерела`.

## Writing rules

- Ukrainian; established English terms stay in parentheses on first use: small talk, active listening, calibrated questions.
- Direct, hard tone. No filler, no cheerleading.
- Never invent quotes, numbers or studies. Cite only what is certain, with the source listed at the end of the module; mark anything uncertain or leave it out.
- More exercises than theory. Modern examples: chats, work, online, not the 1930s.
- From Carnegie keep only what held up (genuine interest, listening, names); replace dated tricks with research.
- `<details>`/`<summary>` are the only raw HTML the renderer passes, on their own lines. Inside code fences use `Label:` lines, not `#` headings.

## Release process

Push only when the user asks. Before a push add or extend a `## Випуск — <D місяця YYYY>` section at the top of `pages/99-whats-new.md` (one bullet per meaningful content commit, linking the page slug), rebuild, commit.
