---
title: SIF3008 Pages build
---

# SIF3008 Pages build

The site uses Jekyll for the course notes. Pages hosts the tight-binding, exchange-interaction and magnetic-free-energy lecture MP4s. The band-folding and Drude lessons use YouTube editions `LQZxZXpzkoc` and `tJbWcrcRUUA`, respectively. Each lecture uses one timeline for its chapters, captions and timed H5P activity. The notebooks run in JupyterLite with a Pyodide kernel.

## Preview locally

Use Python 3.12 and the [GitHub Pages Jekyll dependencies](https://docs.github.com/en/pages/setting-up-a-github-pages-site-with-jekyll/testing-your-github-pages-site-locally-with-jekyll). Run these commands from the repository root with Jekyll available in the shell:

```sh
python -m pip install -r requirements-pages-lab.txt
jekyll build --destination .preview/SIF3008
python scripts/build_drude_lab.py --output-dir .preview/SIF3008/docs/electronic-structure/drude-interactive/python
python scripts/build_band_folding_lab.py --output-dir .preview/SIF3008/docs/electronic-structure/band-folding-interactive/python
python scripts/build_tight_binding_lab.py --output-dir .preview/SIF3008/docs/electronic-structure/tight-binding-interactive/python
python scripts/build_exchange_interaction_lab.py --output-dir .preview/SIF3008/docs/magnetism/exchange-interaction-interactive/python
python scripts/build_magnetic_free_energy_lab.py --output-dir .preview/SIF3008/docs/magnetism/magnetic-free-energy-interactive/python
python scripts/check_tight_binding_model.py
python scripts/check_drude_pages.py --build .preview/SIF3008
python scripts/check_band_folding_pages.py --build .preview/SIF3008
python scripts/check_tight_binding_pages.py --build .preview/SIF3008
python scripts/check_exchange_interaction_pages.py --build .preview/SIF3008
python scripts/check_magnetic_free_energy_pages.py --build .preview/SIF3008
python -m http.server 8765 --bind 127.0.0.1 --directory .preview
```

Open `http://127.0.0.1:8765/SIF3008/`. For the first Python run, allow JupyterLite to initialize and select **Python (Pyodide)** if prompted. The first session needs network access. Use the lab's download command to keep your work.

For the exchange-interaction lesson, open `http://127.0.0.1:8765/SIF3008/docs/magnetism/exchange-interaction-interactive/`. You can also open the source HTML directly for the graphs and practice questions. Use the served preview for the browser Python lab.

The magnetic-free-energy lesson starts at `http://127.0.0.1:8765/SIF3008/docs/magnetism/magnetic-free-energy-interactive/`. Test chapter navigation and questions with a loopback server that supports byte ranges for the MP4. [Watch & Question rebuild and verification](magnetism/magnetic-free-energy-interactive/watch/README.md)

## Publish and verify

Select **GitHub Actions** as the source under [Settings → Pages](https://github.com/ph7klw76/SIF3008/settings/pages). The workflow builds on pull requests and deploys from `main` using GitHub's Pages permissions. From the workflow page, **Run workflow** starts a fresh deployment if the Pages source was configured after the last push.

The final job compares the deployed homepage, interactive assets, native H5P, captions, and notebooks against the checked-in source. It also checks the older note routes and the JupyterLite notebook indexes. Open the deployed course in a browser to exercise streaming and Python execution. The static site provides formative feedback without an account-linked gradebook.

[Pages workflow](https://github.com/ph7klw76/SIF3008/actions/workflows/pages.yml) · [GitHub course source](https://github.com/ph7klw76/SIF3008)
