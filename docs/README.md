# Condensed Matter Physics Course Notes

Follow the four chapters in order, or open an interactive lesson alongside its notes. For standalone simulations, see the [examples guide](../examples/README.md). For editable lesson files and teaching downloads, see the [lesson source guide](lesson-sources.md).

[Course homepage](https://ph7klw76.github.io/SIF3008/) · [Electronic structure](#chapter-1-electronic-structure-and-transport) · [Dielectrics](#chapter-2-dielectrics-and-ferroelectrics) · [Magnetism](#chapter-3-magnetism-and-magnetic-recording) · [Superconductivity](#chapter-4-superconductivity)

## Chapter 1 Electronic Structure and Transport

Begin with the Drude and Sommerfeld electron gases, then study transport, electrons in periodic potentials, and band structure.

### Interactive lessons in electronic structure

| Lesson | Python lab |
| --- | --- |
| [Drude and free-electron models](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/drude-interactive/) | [Drude lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/drude-interactive/python/lab/index.html?path=drude-lab.ipynb) |
| [Kronig–Penney model](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/) | [Kronig–Penney lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/python/lab/index.html?path=kronig-penney-interactive.ipynb) |
| [Tight binding](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/tight-binding-interactive/) | [Tight-binding lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/tight-binding-interactive/python/lab/index.html?path=tight-binding-lab.ipynb) |
| [Band folding and density of states](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/band-folding-interactive/) | [Band-folding lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/band-folding-interactive/python/lab/index.html?path=band-folding-lab.ipynb) |

### Electron gas and transport

- [Drude and free-electron models](electronic-structure/drude-and-free-electron-models.md)
- [Drude model and the Wiedemann–Franz law](electronic-structure/drude-model-and-wiedemann-franz-law.md)
- [Sommerfeld free-electron model](electronic-structure/sommerfeld-free-electron-model.md)
- [Density of states and the Fermi–Dirac distribution](electronic-structure/density-of-states-and-fermi-dirac-distribution.md)
- [Free-electron Fermi surface](electronic-structure/fermi-surface-visualization.md)
- [Sommerfeld specific heat](electronic-structure/sommerfeld-specific-heat.md)
- [Deriving the electronic specific heat](electronic-structure/electronic-specific-heat-derivation.md)
- [Sommerfeld expansion](electronic-structure/sommerfeld-expansion.md)
- [Boltzmann transport equation for electrons](electronic-structure/boltzmann-transport-equation.md)
- [Boltzmann transport equation in depth](electronic-structure/boltzmann-transport-equation-in-depth.md)
- [Deriving the current density](electronic-structure/current-density.md)

### Bands and periodic potentials

- [Nearly free-electron model](electronic-structure/nearly-free-electron-model.md)
- [Kronig–Penney model](electronic-structure/kronig-penney-model.md)
- [Deriving the Kronig–Penney delta-comb model](electronic-structure/kronig-penney-delta-comb-derivation.md)
- [Tight-binding model](electronic-structure/tight-binding-model.md)
- [Tight-binding Python example](electronic-structure/tight-binding-python-example.md)
- [Reciprocal space and density of states](electronic-structure/reciprocal-space-and-density-of-states.md)
- [Reciprocal-space code walkthrough](electronic-structure/reciprocal-space-code-walkthrough.md)
- [Band folding](electronic-structure/band-folding.md)
- [Band-folding code walkthrough](electronic-structure/band-folding-code-walkthrough.md)
- [Effective mass](electronic-structure/effective-mass.md)
- [Bloch dynamics](electronic-structure/bloch-dynamics.md)
- [Quantum tunnelling](electronic-structure/quantum-tunnelling.md)

## Chapter 2 Dielectrics and Ferroelectrics

Connect microscopic polarizability to macroscopic response, then explore piezoelectricity, interfaces, heating, and ferroelectric hysteresis.

### Polarization and dielectric response

- [Interactive dielectric polarization viewer](dielectrics-and-ferroelectrics/dielectric-polarization-viewer.md)
- [Dielectric response](dielectrics-and-ferroelectrics/dielectric-response.md)
- [Clausius–Mossotti and Lorentz–Lorenz relations](dielectrics-and-ferroelectrics/clausius-mossotti-and-lorentz-lorenz.md)
- [Piezoelectric effect simulator](dielectrics-and-ferroelectrics/piezoelectric-effect-simulator.md)
- [Molecular polarizability and the greenhouse effect](dielectrics-and-ferroelectrics/molecular-polarizability-and-greenhouse-effect.md)
- [Microwave heating of water](dielectrics-and-ferroelectrics/microwave-heating.md)
- [Reflection in metals and dielectrics](dielectrics-and-ferroelectrics/reflection-in-metals-and-dielectrics.md)

### Ferroelectricity

- [Landau theory of ferroelectricity](dielectrics-and-ferroelectrics/landau-theory-of-ferroelectricity.md)
- [Ferroelectric hysteresis visualizer](dielectrics-and-ferroelectrics/ferroelectric-hysteresis.md)
- [Dielectric and ferroelectric application sandbox](dielectrics-and-ferroelectrics/dielectric-and-ferroelectric-sandbox.md)

## Chapter 3 Magnetism and Magnetic Recording

Study exchange, molecular-field models, and magnetic free energy before applying those ideas to thermal stability and hard-disk recording.

### Interactive lessons in magnetism

| Lesson | Python lab |
| --- | --- |
| [Exchange interaction](https://ph7klw76.github.io/SIF3008/docs/magnetism/exchange-interaction-interactive/) | [Exchange interaction lab](https://ph7klw76.github.io/SIF3008/docs/magnetism/exchange-interaction-interactive/python/lab/index.html?path=exchange-interaction-lab.ipynb) |
| [Magnetic free energy](https://ph7klw76.github.io/SIF3008/docs/magnetism/magnetic-free-energy-interactive/) | [Magnetic free energy lab](https://ph7klw76.github.io/SIF3008/docs/magnetism/magnetic-free-energy-interactive/python/lab/index.html?path=magnetic-free-energy-lab.ipynb) |

### Magnetic interactions and models

- [Exchange interaction in solids](magnetism/exchange-interaction.md)
- [Molecular field](magnetism/molecular-field.md)
- [Curie constant](magnetism/curie-constant.md)
- [Magnetic free energy and the Landau–Lifshitz equation](magnetism/magnetic-free-energy-and-landau-lifshitz.md)
- [Monte Carlo modelling of magnetic interactions](magnetism/monte-carlo-magnetism.md)

### Magnetic storage

- [Superparamagnetism](magnetism/superparamagnetism.md)
- [Thermal stability of magnetic storage](magnetism/thermal-stability-of-magnetic-storage.md)
- [Longitudinal and perpendicular recording](magnetism/longitudinal-and-perpendicular-recording.md)
- [Heat-assisted magnetic recording (HAMR)](magnetism/heat-assisted-magnetic-recording.md)
- [HAMR head design](magnetism/hamr-head-design.md)

## Chapter 4 Superconductivity

Connect the London equations and Cooper pairing to BCS theory, Ginzburg–Landau theory, and quantum locking.

- [London equation](superconductivity/london-equation.md)
- [BCS theory and Cooper-pair formation](superconductivity/bcs-theory.md)
- [Ginzburg–Landau theory](superconductivity/ginzburg-landau-theory.md)
- [Quantum locking in type II superconductors](superconductivity/quantum-locking.md)

## Learning Resources

Practice computational thinking and investigate charge-transport mechanisms in a problem-based perovskite case study.

- [Computational thinking](learning-resources/computational-thinking.md)
- [NG-Perov-7 conduction case study](learning-resources/ng-perov-7-conduction-case-study.txt)

## Questions and Answers

- [Why are dielectric displacement and electric field out of phase?](dielectrics-and-ferroelectrics/dielectric-loss-and-phase-lag.md)
- [Can magnets lose their magnetization over time?](magnetism/loss-of-magnetization.md)
- [Why are unpaired electrons alone insufficient for magnetic order?](magnetism/unpaired-electrons-and-magnetism.md)
- [How do heat- and microwave-assisted magnetic recording compare?](magnetism/hamr-versus-mamr.md)
- [Are the electrons in a Cooper pair entangled?](superconductivity/cooper-pair-entanglement.md)
- [How does superconducting wavefunction rigidity change near the critical temperature?](superconductivity/superconducting-coherence.md)
- [Why do Cooper pairs have opposite momenta and spins, and how do phonons mediate attraction?](superconductivity/cooper-pair-momenta-spins-and-phonons.md)

## Further Reading

- [Computational study of the Ising model via Python simulation](https://www.linkedin.com/pulse/computational-study-ising-model-via-python-simulation-kai-lin-woon-gcxjc)
- [Mean field theory in magnetism](https://www.linkedin.com/pulse/mean-field-theory-magnetism-kai-lin-woon-o9omc/)

![SIF3008 course image](https://github.com/user-attachments/assets/bb34fc3f-f9d5-42d6-880c-281020267bc6)
