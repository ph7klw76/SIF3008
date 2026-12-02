# Band folding and the density of states

Does doubling a unit cell open an energy gap? Work through two predictions and compare a relabelled lattice with a chain whose bond strengths actually alternate.

[Open the lesson](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/band-folding-interactive/) · [Watch the lecture](https://youtu.be/LQZxZXpzkoc) · [Launch the Python lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/band-folding-interactive/python/lab/index.html?path=band-folding-lab.ipynb)

- **Watch & Question** pauses the H5P video at each prediction and links back to the relevant explanation.
- **Model explorer** shows how cell size and alternating hopping affect the reduced zone, folded bands and energy gap.
- **Python lab** tests full-zone state counting, explores filling, and checks when the density of states stays the same.

Use the [band-folding notes](../band-folding.md) and [reciprocal-space notes](../reciprocal-space-and-density-of-states.md) for derivations and context. Download the [notebook](lab/band-folding-lab.ipynb), [English captions](assets/band-folding-captions.vtt), or [native H5P activity](h5p/band-folding-interactive-video.h5p). Choose **Python (Pyodide)** if the browser lab asks for a kernel. The first session needs internet access. Download any work you want to retain.

The [lecture configuration](assets/lecture.json) connects the YouTube edition to the verified render, chapters and timed interactions. See the [lesson verification report](verification.json), the [Pages build guide](../../pages-build.md), and the [H5P notices](h5p/NOTICE.md).

To update the release configuration after a lecture revision, run the [configuration builder](../../../scripts/build_band_folding_config.py) with the authoritative timeline, media verification report and measured YouTube duration. Generate the native and web activity from that configuration using the [H5P rebuild guide](h5p/source/README.md).

The models are synthetic, spinless, nearest-neighbour tight-binding examples. Energies are in units of the reference hopping amplitude. The density of states is normalised per primitive cell.
