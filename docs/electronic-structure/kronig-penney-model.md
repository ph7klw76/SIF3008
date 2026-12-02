---
permalink: "/Kronig-Penney_Model.html"
---
# Understanding the Kronig-Penney Model with Python

[Watch & Question, model explorer and Python lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/)

The Kronig-Penney Model is a simplified quantum mechanical model that describes the behavior of electrons in a crystal lattice, which is a repeating structure of atoms. This model helps us understand how electrons interact with a periodic potential — the potential energy an electron feels due to the regularly spaced atoms in a solid. By analyzing this behavior, we can explore the concept of energy bands and band gaps, which are crucial to understanding semiconductors, insulators, and conductors.

In this blog, we will walk through the Kronig-Penney model, how it works, and how we can implement it in Python using numerical methods and plotting. This includes solving the model's core equation and visualizing the formation of energy bands — the allowed and forbidden energy levels of electrons in a crystal lattice.

## What is the Kronig-Penney Model?

In quantum mechanics, the behavior of electrons in a periodic potential can be described by solving Schrödinger's equation. The Kronig-Penney model simplifies this by representing the potential as a series of rectangular barriers (a periodic step function). Despite being a simplified model, it provides insight into how energy bands and band gaps form in real materials.

The equation used here describes the limit in which the barrier width $b$ shrinks and its height $V_0$ grows at fixed area $U=V_0b$. Put $x=\alpha a$ with $\alpha=\sqrt{2mE}/\hbar$. The one-cell transfer matrix gives

$$
\cos(ka)=F(x),\qquad F(x)=\cos x+P\frac{\sin x}{x},\qquad P=\frac{maU}{\hbar^2}.
$$

Here $a$ is the period, $m$ is the electron mass, and $k$ is the Bloch wavevector. The integrated barrier strength $U$ has units of energy times length and $P$ is dimensionless. The continuous limit at $x=0$ gives $F(0)=1+P$. [Derivation by matching the wavefunction and its derivative](https://ph7klw76.github.io/SIF3008/CP_derivation.html)

## Implementing the Kronig-Penney Model in Python

An energy belongs to some band if $|F(x)|\leq 1$. To find the energy for a specific $k$, solve the root condition $F(x)-\cos(ka)=0$ within each band. The band edges can be found at $F(x)=\pm 1$. The lab brackets the roots and uses bisection. This gives well-defined band edges even when an energy grid is too coarse to resolve a narrow gap.

[Download the canonical Python model](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/lab/model.py) and save it as **kronig_penney_model.py** next to this example. The lattice period is in nanometres, the horizontal coordinate is the dimensionless Bloch phase $ka$, and energies are in electron volts.

```python
from math import pi

import matplotlib.pyplot as plt

from kronig_penney_model import band_edges_x, dispersion_x, energy_scale_ev

period_nm = 0.50
strength = 10
scale = energy_scale_ev(period_nm)
phases = [pi * step / 80 for step in range(-80, 81)]

for band in range(2):
    energies = [scale * dispersion_x(phase, strength, band)**2 for phase in phases]
    plt.plot(phases, energies, label=f"Band {band + 1}")

lower_edge = scale * band_edges_x(strength, 0)[1]**2
upper_edge = scale * band_edges_x(strength, 1)[0]**2
print(f"First gap: {upper_edge - lower_edge:.3f} eV")

plt.xlabel("Bloch phase ka")
plt.ylabel("Energy (eV)")
plt.legend()
plt.show()
```

## Discussion of the Results

For $a=0.50$ nm and $P=10$, the first band ends at 1.504 eV and the second begins at 4.293 eV. Both edges occur at the zone boundary, $ka=\pm\pi$. Their difference is **2.789 eV**. The lower edge has a standing wave with a node at every barrier. At fixed $a$, increasing $P$ shifts the upper edge up while the lower edge stays at $x=\pi$. The two branches meet at the zone boundary in the free-electron limit $P=0$.

The band structure is symmetric in $k$ for this real potential, and it repeats under reciprocal-lattice shifts. The gap illustrates why periodic potentials matter for solids. Band filling and the full band structure enter when using this idea to classify real materials.

## Band gap scaling

At the first gap, the lower edge is $x=\pi$ and the upper edge is $x=\pi+\delta$ with $0<\delta<\pi$ for $P>0$. Setting $F(\pi+\delta)=-1$ gives

$$
P=(\pi+\delta)\tan(\delta/2).
$$

For $P\ll1$, $\delta\simeq 2P/\pi$. With $E_0=\hbar^2/(2ma^2)$, the leading gap is

$$
\Delta E=E_0[(\pi+\delta)^2-\pi^2]\simeq 4E_0P=\frac{2U}{a}.
$$

At fixed $P$, the dimensionless band edges are fixed, so the gap in electron volts scales as $a^{-2}$. Holding $U$ fixed makes $P$ vary with $a$. The Python lab compares these two experiments.

## Plotting the discriminant with Tkinter

The sliders change the inputs to the delta-comb strength $P$. The horizontal lines at $F=\pm1$ identify the intervals that contain allowed energies.

```python
import tkinter as tk
from tkinter import ttk
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# Constants for the equations
m = 9.10938356e-31      # mass (kg)
h_bar = 1.0545718e-34   # reduced Planck's constant (J·s)

def update_plot(event=None):
    # Retrieve slider values
    V = V_slider.get()
    ao = ao_slider.get()
    bo = bo_slider.get()

    # Calculate physical parameters from the slider values
    V0 = V * 1.602176634e-19  # Convert V to Joules (potential energy)
    b = ao * 1e-10            # Convert ao to meters
    a = bo * 1e-10            # Convert bo to meters

    # Define x-axis data and compute function values
    alpha_a = np.linspace(0.1, 20, 400)
    P = m * V0 * a * b / h_bar**2
    y1 = P * (np.sin(alpha_a) / alpha_a) + np.cos(alpha_a)
    y2 = np.ones_like(alpha_a)    # upper band threshold
    y3 = -np.ones_like(alpha_a)   # lower band threshold

    # Clear the current axes and plot the new data
    ax.clear()
    ax.plot(alpha_a, y1, label='P*sin(αa)/(αa) + cos(αa)')
    ax.plot(alpha_a, y2, '--', label='+1')
    ax.plot(alpha_a, y3, '--', label='−1')

    ax.set_xlabel('αa')
    ax.set_ylabel('Function values')
    ax.set_title(f'Plot of Functions (V0={V0:.3e}, a={a:.3e}, b={b:.3e})')
    ax.legend()

    # Redraw the canvas with the updated plot
    canvas.draw()

# Create the main Tkinter window
root = tk.Tk()
root.title("Tkinter and Matplotlib Plot")

# Create a frame for the plot
plot_frame = ttk.Frame(root)
plot_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

# Create a matplotlib Figure and an Axes
fig = Figure(figsize=(8, 6), dpi=100)
ax = fig.add_subplot(111)

# Embed the matplotlib figure in the Tkinter window using FigureCanvasTkAgg
canvas = FigureCanvasTkAgg(fig, master=plot_frame)
canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

# Create a frame for the sliders
slider_frame = ttk.Frame(root)
slider_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)

# V slider
V_label = ttk.Label(slider_frame, text="V₀ (eV)")
V_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")
V_slider = tk.Scale(slider_frame, from_=0.1, to=100, orient=tk.HORIZONTAL,
                    resolution=0.1, length=300, command=update_plot)
V_slider.set(25)
V_slider.grid(row=0, column=1, padx=5, pady=5)

# ao slider
ao_label = ttk.Label(slider_frame, text="Width b (Å)")
ao_label.grid(row=1, column=0, padx=5, pady=5, sticky="w")
ao_slider = tk.Scale(slider_frame, from_=1, to=10, orient=tk.HORIZONTAL,
                     resolution=0.1, length=300, command=update_plot)
ao_slider.set(5)
ao_slider.grid(row=1, column=1, padx=5, pady=5)

# bo slider
bo_label = ttk.Label(slider_frame, text="Period a (Å)")
bo_label.grid(row=2, column=0, padx=5, pady=5, sticky="w")
bo_slider = tk.Scale(slider_frame, from_=1, to=10, orient=tk.HORIZONTAL,
                     resolution=0.1, length=300, command=update_plot)
bo_slider.set(5)
bo_slider.grid(row=2, column=1, padx=5, pady=5)

# Create the initial plot
update_plot()

# Start the Tkinter event loop
root.mainloop()
```

