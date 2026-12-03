# 51.run / 羊驼出海

- Production website: https://51.run (LLAMA VISA / 羊驼出海).
- Source repository: https://github.com/lmagic1977/alpaca-overseas, branch main.
- Hosting: existing Vercel project. Preserve its domain and deployment configuration.
- Generate tracked static pages with `python3 tools/build.py`; source is in `src/` and `tools/`, generated output is `site/`.
- Vercel runs `node tools/fetch-assets.mjs`, copying `site/` into `public/` and fetching images.
- EW3 section is `/ew3`, generated using `tools/ew3.py`. Source documents are in `src/downloads/` and copied to `site/downloads/`.
- Availability list is dated 2026-11-17. Preserve original job IDs, wages, units and filing estimates. Do not describe filing estimates as approval or arrival dates, or claim unverified availability.
- Contact links use `/contact?service=...&msg=...`; the existing form pre-fills these parameters.
- Read current source and remote state before changes; verify production separately after publishing.
