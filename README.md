# holdinggroundproject.org

The Holding Ground website ("Night Shift" design). Every push to `main` deploys to Netlify.

- `site/` — the deployable site. Netlify publishes this folder as-is (see `netlify.toml`).
- `night-shift-source/` — the source. Edit here, then run `python3 night-shift-source/build_site.py`, which writes into `site/`.
  - `build_site.py` — every page, the raised total (`RAISED`), and the Stripe donation links.
  - `site.css`, `site.js` — styles and script, copied into `site/assets/` by the build.
  - `scene.py` — the pixel-art hero and door mark.
  - `assets.py` — regenerates icons and founder photo sizes (needs `canvas/founder.jpg`, not stored here).
  - `test_site.py` — layout, accessibility and link checks (needs Playwright and `tools/node_modules/axe-core`).
- `site/googlef4b09376b143db36.html` is the Google Search Console verification file. Keep it.
