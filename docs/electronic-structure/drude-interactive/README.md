# Drude and free-electron models

SIF3008 · Electronic structure and transport

Work through the video, make a prediction, and test it using the model equations. [Watch the lecture on YouTube](https://youtu.be/tJbWcrcRUUA) · [English captions and transcript](assets/drude-captions.vtt) · [Full course notes](../drude-and-free-electron-models.md)

## Video chapters

| Time | Topic |
| --- | --- |
| [0:00](https://youtu.be/tJbWcrcRUUA) | Two puzzles in one metal |
| [0:17](https://youtu.be/tJbWcrcRUUA?t=17) | Drude transport |
| [1:04](https://youtu.be/tJbWcrcRUUA?t=64) | Switching on the field |
| [1:27](https://youtu.be/tJbWcrcRUUA?t=87) | Alternating fields |
| [1:54](https://youtu.be/tJbWcrcRUUA?t=114) | Predict the Fermi radius |
| [2:22](https://youtu.be/tJbWcrcRUUA?t=142) | Counting quantum states |
| [2:58](https://youtu.be/tJbWcrcRUUA?t=178) | Heat capacity near the Fermi surface |
| [3:37](https://youtu.be/tJbWcrcRUUA?t=217) | Heat transport and real metals |
| [4:13](https://youtu.be/tJbWcrcRUUA?t=253) | Takeaways and practice |

## Predict before revealing

Pause at the prediction. If electron density doubles, by what factor does the Fermi radius grow in three dimensions? Choose $2^{1/3}$, $2$, or $2^{2/3}$. [Jump to the prediction hold](https://youtu.be/tJbWcrcRUUA?t=134)

<details>
<summary>Reveal the reasoning</summary>
<p>The radius grows by 2<sup>1/3</sup>. The number of occupied states is proportional to the volume of the sphere. Doubling its volume requires a cube-root increase in radius. The Fermi energy grows by 2<sup>2/3</sup> because it is proportional to the radius squared.</p>
</details>

## The model in four equations

For a single electron band with parabolic dispersion, the positive elementary charge magnitude is $e$, carrier density is $n$, electron mass is $m$, and momentum relaxation time is $\tau$.

| Quantity | Equation | Interpretation |
| --- | --- | --- |
| DC conductivity | $\sigma_0=ne^2\tau/m$ | At fixed density and mass, a longer relaxation time increases conductivity. |
| Current after a field step | $J(t)/J_\infty=1-\exp(-t/\tau)$ | At one relaxation time the current reaches about 63% of its steady value. |
| AC response, using $\exp(-i\omega t)$ | $\sigma(\omega)/\sigma_0=1/(1-i\omega\tau)$ | At $\omega\tau=1$ the amplitude falls to $1/\sqrt{2}$ of the DC value and the current lags by 45°. |
| Fermi radius and energy | $k_F=(3\pi^2n)^{1/3}$, $E_F=\hbar^2 k_F^2/(2m)$ | The sphere counts occupied states at 0 K, with two spins per wave-vector state. |

At 300 K, $k_BT\approx0.026\,\mathrm{eV}$, much smaller than the illustrative $E_F\approx7\,\mathrm{eV}$. Occupation changes near the chemical potential and gives an electronic heat capacity proportional to $T$ at low temperature. A periodic lattice potential can produce band gaps, nonspherical Fermi surfaces, and Hall behavior beyond this model.

## Test your reasoning

**1.** At fixed mass and relaxation time, which grows faster when density doubles, the DC conductivity or the Fermi energy?

<details>
<summary>Reveal the scaling</summary>
<p>DC conductivity grows by 2. Fermi energy grows by 2<sup>2/3</sup>, about 1.59.</p>
</details>

**2.** When relaxation time doubles, what happens to the frequency that produces a 45° phase lag?

<details>
<summary>Reveal the frequency change</summary>
<p>It halves. The 45° condition is ωτ = 1, so f = 1/(2πτ).</p>
</details>

## Run the lab

Use the notebook to change density, relaxation time, and drive frequency. Compare the normalized response using $t/\tau$ and $\omega\tau$. The included calculations run in an ordinary Python 3 Jupyter kernel. [Drude and Fermi-gas notebook](lab/drude-lab.ipynb)

The browser edition includes a timed H5P video, transcript navigation, and sliders for the Drude and free-electron equations. The first JupyterLite session downloads its Python kernel. [Open the browser lesson](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/drude-interactive/) · [Launch JupyterLite](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/drude-interactive/python/lab/index.html?path=drude-lab.ipynb) · [Native H5P activity](h5p/drude-interactive-video.h5p) · [Verification record](verification.json)
