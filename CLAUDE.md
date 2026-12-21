# ivangeffner.com

Personal academic website of Ivan Geffner. Plain static site, no build step, no framework.

## Layout
- `index.html`: all page content (bio, background, publications by year, projects).
- `style.css`: all styling (light + dark mode via `prefers-color-scheme`, mobile breakpoint at 720px).
- `assets/`: photo, paper PDFs, and `CV.pdf` (generated, see below).
- `cv/`: LaTeX source of the CV (`cv-llt.tex` + section files, `own-bib.bib` for publications).
- `build-cv.ps1`: rebuilds the CV with latexmk and copies it to `assets/CV.pdf`.
- `CNAME`: custom domain for GitHub Pages. Do not delete.

## Deploying
Hosted on GitHub Pages from the `main` branch of `IvanGeffner/ivangeffner.com`, with HTTPS enforced.
Pushing to `main` publishes the site in about a minute. Nothing else to run.

DNS is managed in HostGator's cPanel Zone Editor (the domain is registered there):
- `@` A records: 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153
- `www` CNAME: ivangeffner.github.io
HostGator takes about a minute to publish DNS edits.

## Rules
- This repo is public. Never commit private data (phone number, home address), not even in LaTeX comments:
  git history is permanent.
- Email addresses are not written literally in `index.html`: links use `class="email"` with
  `data-user`/`data-domain`, and a small script at the bottom assembles them.
- When adding a publication, update both `index.html` and `cv/own-bib.bib`, then run `build-cv.ps1`.
- Keep publications grouped by year, newest first, with the author's own name in `<b>`.
