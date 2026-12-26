# [Andrii Skliar](https://askliar.dev)

## Build and preview

Use Python 3.12. Set up an environment once.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run the build after each edit. It replaces the contents of `dist/`.

```sh
python build.py
python -m http.server 8000 --directory dist
```

Open [localhost:8000](http://localhost:8000/). Push to `main` to publish. GitHub Actions builds the site and deploys only `dist/` to Pages.

## Edit the site

- Edit the bio, links and outside writing in `src/index.html`. Keep the speculative text in `src/scripts.js` in sync with the bio.
- Edit the timeline in `content/work.json`. The first entry supplies the current role, company and `short_description` for the compressed views. The description accepts trusted HTML.
- Edit papers in `content/publications.json`. Each entry names a drawing in `src/sketches/`. The compact views use the short title, caption and SVG icon path from the same entry.
- Edit the layout and interactions in `src/style.css` and `src/scripts.js`. The build renders all three source files as Jinja templates and embeds the assets.
- Keep the CV and domain file in `public/`. The build copies this directory unchanged. GitHub Pages settings control the custom domain.
- To replace the portrait, supply a 540 × 540 WebP in `assets/portrait.webp`. Run `python -m pip install Pillow==12.1.1`, then `python portrait.py`. Commit all three images. Routine builds use the saved images.

## Write a post

Create `content/posts/YYYY-MM-DD-short-title.md`. Use a real date and lowercase letters, numbers and hyphens for the slug.

```markdown
# A plain text title

Write the article here.
```

The build publishes every Markdown file in that folder, including future dates. It lists posts newest first above the external writing. Use only trusted content. Markdown supports raw HTML and fenced code blocks.

## Background and sharing

Add degrees to the end of `content/work.json` with `"type": "degree"`. The compressed résumé lists only employers.

The homepage uses `public/askliar-linkedin.png` for link previews. To regenerate it, install Chrome and run these commands from the repository root.

```sh
npm install --no-save --package-lock=false playwright-core
node linkedin.cjs
```

Commit the updated PNG. The normal Pages build needs no Node dependencies.
