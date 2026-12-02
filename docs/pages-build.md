---
title: SIF3008 Pages build
---

# SIF3008 Pages build

The site uses Jekyll for the course notes. The Drude lesson uses YouTube edition `tJbWcrcRUUA`. Pages hosts the tight-binding lecture MP4. Each lecture uses one timeline for its chapters, captions and timed H5P activity. The notebooks run in JupyterLite with a Pyodide kernel.

## Preview locally

Use Python 3.12 and the [GitHub Pages Jekyll dependencies](https://docs.github.com/en/pages/setting-up-a-github-pages-site-with-jekyll/testing-your-github-pages-site-locally-with-jekyll). Run these commands from the repository root with Jekyll available in the shell:

```sh
python -m pip install -r requirements-pages-lab.txt
jekyll build --destination .preview/SIF3008
python scripts/build_drude_lab.py --output-dir .preview/SIF3008/docs/electronic-structure/drude-interactive/python
python scripts/build_tight_binding_lab.py --output-dir .preview/SIF3008/docs/electronic-structure/tight-binding-interactive/python
python scripts/check_tight_binding_model.py
python scripts/check_drude_pages.py --build .preview/SIF3008
python scripts/check_tight_binding_pages.py --build .preview/SIF3008
python -m http.server 8765 --bind 127.0.0.1 --directory .preview
```

Open `http://127.0.0.1:8765/SIF3008/`. For the first Python run, allow JupyterLite to initialize and select **Python (Pyodide)** if prompted. The first session needs network access. Use the lab's download command to keep your work.

## Publish and verify

Select **GitHub Actions** as the source under [Settings → Pages](https://github.com/ph7klw76/SIF3008/settings/pages). The workflow builds on pull requests and deploys from `main` using GitHub's Pages permissions. From the workflow page, **Run workflow** starts a fresh deployment if the Pages source was configured after the last push.

The final job checks the actual homepage, the legacy `DrudeElectronModel.html` notes, the active H5P and caption assets, and the notebook listing. Open the deployed course in a browser to test real video streaming and Python execution. The static site provides formative feedback without an account-linked gradebook.

[Pages workflow](https://github.com/ph7klw76/SIF3008/actions/workflows/pages.yml) · [GitHub course source](https://github.com/ph7klw76/SIF3008)
