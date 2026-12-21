# ivangeffner.com

Personal academic website of Ivan Geffner. Plain static site: no framework, no npm.

## Layout
- `index.html`: the page. Hand-edited, except the block between `<!-- PUBS:START -->` and
  `<!-- PUBS:END -->`, which is generated. Sections: hero, Research (theme cards), Publications,
  Projects & outreach, About (career, service, competitions).
- `style.css`: all styling (light + dark mode via `prefers-color-scheme`, mobile breakpoint at 760px).
- `favicon.svg`, `assets/` (photo, paper PDFs, generated `CV.pdf`).
- `cv/`: LaTeX source of the CV. `cv/own-bib.bib` is the single source of truth for publications.
- `build_pubs.py`: generates the publication list in `index.html` from `cv/own-bib.bib` (stdlib only).
- `build.ps1`: runs `build_pubs.py`, then builds the CV and copies it to `assets/CV.pdf`
  (`-SkipCV` if no LaTeX is installed).
- `CNAME`: custom domain for GitHub Pages. Do not delete.

## Adding a publication
1. Add the entry to the top of `cv/own-bib.bib` (newest first). Besides the usual fields, set the
   website-only fields documented in that file's header: `shortvenue`, `topics`, `arxiv`, `pdf`,
   `weburl`, `abstract`. `keywords={website}` keeps an entry off the CV.
2. Do not use a field called `venue`: biblatex prints it in the CV.
3. Run `build.ps1` and fix any WARNING lines (unknown topic, unconverted LaTeX in an abstract).
4. Topic keys and labels live in `TOPICS` in `build_pubs.py`; the Research theme cards in
   `index.html` use the same keys in `data-topic`.

## Deploying
Hosted on GitHub Pages from the `main` branch of `IvanGeffner/ivangeffner.com`, HTTPS enforced.
Pushing to `main` publishes the site in about a minute. Commit the generated `index.html` and
`assets/CV.pdf` together with the `.bib` change.

DNS is managed in HostGator's cPanel Zone Editor (the domain is registered there):
- `@` A records: 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153
- `www` CNAME: ivangeffner.github.io
HostGator takes about a minute to publish DNS edits.

## Rules
- This repo is public. Never commit private data (phone number, home address), not even in LaTeX
  comments: git history is permanent.
- Email addresses are not written literally in `index.html`: links use `class="email"` with
  `data-user`/`data-domain`, and the script at the bottom assembles them.
- Don't state personal facts about Ivan that he hasn't confirmed.
- Courses are listed in two places: the Teaching section of `index.html` and `cv/teaching.tex`.
  Update both.
- After visual changes, check the page at desktop width and at 390px (e.g. headless Edge screenshot
  of an iframe, since headless windows have a minimum width).
