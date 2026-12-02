---
title: SIF3008 Pages build
---

# SIF3008 Pages build

The site uses Jekyll for the course notes and JupyterLite with Pyodide for the six browser labs. GitHub Pages serves the Kronig–Penney, tight-binding, exchange-interaction and magnetic-free-energy lectures as MP4s. Drude and band folding use YouTube editions `tJbWcrcRUUA` and `LQZxZXpzkoc`, respectively. The [lesson source map](lesson-sources.md) links the active media configurations, timelines, captions and H5P packages.

## Preview locally

Use Python 3.12, Node.js and the GitHub Pages Jekyll dependencies. Run these commands from the repository root with Jekyll available in the shell. [Local Jekyll setup](https://docs.github.com/en/pages/setting-up-a-github-pages-site-with-jekyll/testing-your-github-pages-site-locally-with-jekyll)

```sh
python -m pip install -r requirements-pages-lab.txt
jekyll build --destination .preview/SIF3008
python scripts/build_drude_lab.py --output-dir .preview/SIF3008/docs/electronic-structure/drude-interactive/python
python scripts/build_band_folding_lab.py --output-dir .preview/SIF3008/docs/electronic-structure/band-folding-interactive/python
python scripts/build_tight_binding_lab.py --output-dir .preview/SIF3008/docs/electronic-structure/tight-binding-interactive/python
python scripts/build_exchange_interaction_lab.py --output-dir .preview/SIF3008/docs/magnetism/exchange-interaction-interactive/python
python scripts/build_magnetic_free_energy_lab.py --output-dir .preview/SIF3008/docs/magnetism/magnetic-free-energy-interactive/python
python scripts/build_kronig_penney_lab.py --output-dir .preview/SIF3008/docs/electronic-structure/kronig-penney-interactive/python
python scripts/check_tight_binding_model.py
python scripts/check_drude_pages.py --build .preview/SIF3008
python scripts/check_band_folding_pages.py --build .preview/SIF3008
python scripts/check_tight_binding_pages.py --build .preview/SIF3008
python scripts/check_exchange_interaction_pages.py --build .preview/SIF3008
python -B docs/magnetism/magnetic-free-energy-interactive/lab/generate_parity.py --check
node scripts/check_magnetic_free_energy_model.cjs
python scripts/check_magnetic_free_energy_pages.py --build .preview/SIF3008
python scripts/check_kronig_penney_model.py
python scripts/check_kronig_penney_pages.py --build .preview/SIF3008
python -m http.server 8765 --bind 127.0.0.1 --directory .preview
```

Open `http://127.0.0.1:8765/SIF3008/`. For the first Python run, allow JupyterLite to initialize and select **Python (Pyodide)** if prompted. The first session needs network access. Use the lab's download command to keep your work.

Use the static preview to check navigation and launch the browser labs. To test seeking and timed questions against a local MP4, use a loopback server that supports HTTP byte ranges. The lesson-specific guides describe the local playback probes. [Kronig–Penney](electronic-structure/kronig-penney-interactive/h5p/source/README.md) · [Tight binding](electronic-structure/tight-binding-interactive/h5p/README.md) · [Exchange interaction](magnetism/exchange-interaction-interactive/watch/README.md) · [Magnetic free energy](magnetism/magnetic-free-energy-interactive/watch/README.md)

## Publish and verify

Select **GitHub Actions** as the source under [Settings → Pages](https://github.com/ph7klw76/SIF3008/settings/pages). The workflow builds on pull requests and deploys from `main` using GitHub's Pages permissions. From the workflow page, **Run workflow** starts a fresh deployment if the Pages source was configured after the last push.

The final job uses the deployed Pages URL to check all six lessons. Its checks cover the current homepage, legacy note routes, published media and activity assets, and the JupyterLite notebook indexes. To repeat the checks from the repository root, set `COURSE_URL` to the deployed site URL.

```sh
python scripts/check_drude_pages.py --site-url "$COURSE_URL"
python scripts/check_band_folding_pages.py --site-url "$COURSE_URL"
python scripts/check_tight_binding_pages.py --site-url "$COURSE_URL"
python scripts/check_exchange_interaction_pages.py --site-url "$COURSE_URL"
python scripts/check_magnetic_free_energy_pages.py --site-url "$COURSE_URL"
python scripts/check_kronig_penney_pages.py --site-url "$COURSE_URL"
```

Open the deployed lessons in a browser to test playback, timed questions and Python execution. The static site provides formative feedback without an account-linked gradebook.

[Pages workflow](https://github.com/ph7klw76/SIF3008/actions/workflows/pages.yml) · [GitHub course source](https://github.com/ph7klw76/SIF3008)
