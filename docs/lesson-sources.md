---
title: Interactive lesson sources
---

# Interactive lesson sources

Use the [course index](README.md) for learner activities and the [Pages build guide](pages-build.md) to preview or verify the site. The [Pages workflow](../.github/workflows/pages.yml) builds the browser labs and checks the deployed lesson assets.

## Electronic structure and transport

### Drude and free-electron models

| Component | Source |
| --- | --- |
| Notes and lesson | [Course notes](electronic-structure/drude-and-free-electron-models.md) · [Lesson page](electronic-structure/drude-interactive/index.html) |
| Media and timing | [Published video](https://youtu.be/tJbWcrcRUUA) · [Lecture configuration](electronic-structure/drude-interactive/assets/lecture.json) · [English captions](electronic-structure/drude-interactive/assets/drude-captions.vtt) |
| H5P | [Native video activity](electronic-structure/drude-interactive/h5p/drude-interactive-video.h5p) · [Rebuild source](electronic-structure/drude-interactive/h5p/source/) · [Component notices](electronic-structure/drude-interactive/h5p/NOTICE.md) |
| Model and notebook | [Browser model](electronic-structure/drude-interactive/lab/drude-explorer.js) · [Python notebook](electronic-structure/drude-interactive/lab/drude-lab.ipynb) · [Lab builder](../scripts/build_drude_lab.py) |
| Verification | [Lesson verification](electronic-structure/drude-interactive/verification.json) · [Pages checks](../scripts/check_drude_pages.py) |

### Kronig–Penney model

| Component | Source |
| --- | --- |
| Notes and lesson | [Course notes](electronic-structure/kronig-penney-model.md) · [Delta-comb derivation](electronic-structure/kronig-penney-delta-comb-derivation.md) · [Lesson page](electronic-structure/kronig-penney-interactive/index.html) · [Rebuild guide](electronic-structure/kronig-penney-interactive/README.md) |
| Media and timing | [MP4 source](electronic-structure/kronig-penney-interactive/media/kronig-penney.mp4) · [Lecture configuration](electronic-structure/kronig-penney-interactive/assets/lecture.json) · [Measured timeline](electronic-structure/kronig-penney-interactive/assets/timeline.json) · [English captions](electronic-structure/kronig-penney-interactive/assets/kronig-penney-captions.vtt) |
| H5P | [Native video activity](electronic-structure/kronig-penney-interactive/h5p/kronig-penney-interactive-video.h5p) · [Rebuild source](electronic-structure/kronig-penney-interactive/h5p/source/) · [Component notices](electronic-structure/kronig-penney-interactive/h5p/NOTICE.md) |
| Model and notebook | [Canonical Python model](electronic-structure/kronig-penney-interactive/lab/model.py) · [Browser solver](electronic-structure/kronig-penney-interactive/lab/model.mjs) · [Python notebook](electronic-structure/kronig-penney-interactive/lab/kronig-penney-interactive.ipynb) · [Lab builder](../scripts/build_kronig_penney_lab.py) |
| Verification | [Model checks](../scripts/check_kronig_penney_model.py) · [Pages checks](../scripts/check_kronig_penney_pages.py) |

### Tight binding

| Component | Source |
| --- | --- |
| Notes and lesson | [Course notes](electronic-structure/tight-binding-model.md) · [Lesson page](electronic-structure/tight-binding-interactive/index.html) |
| Media and timing | [Published MP4](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/tight-binding-interactive/media/tight-binding-jett.mp4) · [Lecture configuration](electronic-structure/tight-binding-interactive/assets/lecture.json) · [Measured timeline](electronic-structure/tight-binding-interactive/assets/timeline.json) · [English captions](electronic-structure/tight-binding-interactive/assets/tight-binding-captions.vtt) |
| H5P | [Native video activity](electronic-structure/tight-binding-interactive/h5p/tight-binding-interactive-video.h5p) · [Rebuild guide](electronic-structure/tight-binding-interactive/h5p/README.md) · [Component notices](electronic-structure/tight-binding-interactive/h5p/NOTICE.md) |
| Model and notebook | [Canonical Python model](electronic-structure/tight-binding-interactive/lab/tight_binding_model.py) · [Browser model](electronic-structure/tight-binding-interactive/assets/tight-binding.mjs) · [Python notebook](electronic-structure/tight-binding-interactive/lab/tight-binding-lab.ipynb) · [Lab builder](../scripts/build_tight_binding_lab.py) |
| Verification | [Video verification](electronic-structure/tight-binding-interactive/assets/video-verification.json) · [Model checks](../scripts/check_tight_binding_model.py) · [Pages checks](../scripts/check_tight_binding_pages.py) |

### Band folding and density of states

| Component | Source |
| --- | --- |
| Notes and lesson | [Band folding](electronic-structure/band-folding.md) · [Reciprocal space and density of states](electronic-structure/reciprocal-space-and-density-of-states.md) · [Lesson page](electronic-structure/band-folding-interactive/index.html) |
| Media and timing | [Published video](https://youtu.be/LQZxZXpzkoc) · [Lecture configuration](electronic-structure/band-folding-interactive/assets/lecture.json) · [English captions](electronic-structure/band-folding-interactive/assets/band-folding-captions.vtt) |
| H5P | [Native video activity](electronic-structure/band-folding-interactive/h5p/band-folding-interactive-video.h5p) · [Rebuild source](electronic-structure/band-folding-interactive/h5p/source/) · [Component notices](electronic-structure/band-folding-interactive/h5p/NOTICE.md) |
| Model and notebook | [Canonical Python model](electronic-structure/band-folding-interactive/lab/band_folding_model.py) · [Browser model](electronic-structure/band-folding-interactive/lab/band-folding-explorer.js) · [Python notebook](electronic-structure/band-folding-interactive/lab/band-folding-lab.ipynb) · [Lab builder](../scripts/build_band_folding_lab.py) |
| Verification | [Lesson verification](electronic-structure/band-folding-interactive/verification.json) · [Pages checks](../scripts/check_band_folding_pages.py) |

## Magnetism and magnetic recording

### Exchange interaction

| Component | Source |
| --- | --- |
| Notes and lesson | [Course notes](magnetism/exchange-interaction.md) · [Companion derivations](magnetism/exchange-interaction-interactive/notes.html) · [Lesson page](magnetism/exchange-interaction-interactive/index.html) |
| Media and timing | [MP4 source](magnetism/exchange-interaction-interactive/media/exchange-interaction.mp4) · [Measured timeline](magnetism/exchange-interaction-interactive/watch/source/timeline.json) · [Player configuration](magnetism/exchange-interaction-interactive/watch/timeline-derived.json) · [English captions](magnetism/exchange-interaction-interactive/watch/captions.vtt) |
| H5P | [Native video activity](magnetism/exchange-interaction-interactive/watch/exchange-interaction-video.h5p) · [Watch & Question rebuild guide](magnetism/exchange-interaction-interactive/watch/) · [Component notices](magnetism/exchange-interaction-interactive/watch/NOTICE.md) |
| Model and notebook | [Canonical Python model](magnetism/exchange-interaction-interactive/lab/exchange_model.py) · [Browser model](magnetism/exchange-interaction-interactive/assets/exchange-model.js) · [Python notebook](magnetism/exchange-interaction-interactive/lab/exchange-interaction-lab.ipynb) · [Lab builder](../scripts/build_exchange_interaction_lab.py) |
| Verification | [Model parity data](magnetism/exchange-interaction-interactive/lab/model-parity.json) · [Pages checks](../scripts/check_exchange_interaction_pages.py) |

### Magnetic free energy and Landau–Lifshitz dynamics

| Component | Source |
| --- | --- |
| Notes and lesson | [Course notes](magnetism/magnetic-free-energy-and-landau-lifshitz.md) · [Companion derivations](magnetism/magnetic-free-energy-interactive/physics-notes.html) · [Lesson page](magnetism/magnetic-free-energy-interactive/index.html) |
| Media and timing | [MP4 source](magnetism/magnetic-free-energy-interactive/media/magnetic-free-energy-and-landau-lifshitz.mp4) · [Measured timeline](magnetism/magnetic-free-energy-interactive/watch/source/timeline.json) · [Player configuration](magnetism/magnetic-free-energy-interactive/watch/timeline-derived.json) · [English captions](magnetism/magnetic-free-energy-interactive/watch/captions.vtt) |
| H5P | [Native video activity](magnetism/magnetic-free-energy-interactive/watch/magnetic-free-energy-video.h5p) · [Native practice activity](magnetism/magnetic-free-energy-interactive/watch/magnetic-free-energy-practice.h5p) · [Rebuild source](magnetism/magnetic-free-energy-interactive/watch/source/) · [Component notices](magnetism/magnetic-free-energy-interactive/watch/NOTICE.md) |
| Model and notebook | [Canonical Python model](magnetism/magnetic-free-energy-interactive/lab/macrospin_model.py) · [Browser model](magnetism/magnetic-free-energy-interactive/assets/model.js) · [Python notebook](magnetism/magnetic-free-energy-interactive/lab/magnetic-free-energy-lab.ipynb) · [Lab builder](../scripts/build_magnetic_free_energy_lab.py) |
| Verification | [Video verification](magnetism/magnetic-free-energy-interactive/assets/video-verification.json) · [Model checks](../scripts/check_magnetic_free_energy_model.cjs) · [Pages checks](../scripts/check_magnetic_free_energy_pages.py) |
