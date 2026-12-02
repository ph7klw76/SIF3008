---
permalink: "/CP_derivation.html"
---

[Interactive Kronig–Penney lecture and Python lab](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/)

# Deriving the Kronig–Penney delta-comb model

[Open the interactive Kronig–Penney lecture](https://ph7klw76.github.io/SIF3008/docs/electronic-structure/kronig-penney-interactive/)

## 1. Set up the model

Consider a one-dimensional periodic potential consisting of delta barriers at $s=na$ for integers $n$. These idealize rectangular barriers of width $b$ and height $V_0$ as $b\to 0$ at fixed area $U=V_0b$. The repulsive model uses $U\geq 0$ and period $a>0$.

$$
V(s)=U\sum_n\delta(s-na),\qquad
-\frac{\hbar^2}{2m}\psi''(s)+V(s)\psi(s)=E\psi(s).
$$

$U$ has units of energy times length. The work below uses the dimensionless parameter $P=maU/\hbar^2$.

## 2. Solve Schrödinger’s equation in one unit cell

Between any neighboring barriers, $V(s)=0$. With $\alpha=\sqrt{2mE}/\hbar$, the solution is a linear combination of $e^{i\alpha s}$ and $e^{-i\alpha s}$. Put $x=\alpha a$ and collect $\psi$ and its scaled derivative into

$$
\mathbf{y}(s)=\begin{pmatrix}\psi(s)\\a\psi'(s)\end{pmatrix}.
$$

Free propagation from $0^+$ to $a^-$ is given by

$$
\mathbf{y}(a^-)=Q(x)\mathbf{y}(0^+),\qquad
Q(x)=\begin{pmatrix}
\cos x & \sin x/x\\
-x\sin x & \cos x
\end{pmatrix}.
$$

The entries have continuous limits at $x=0$.

## 3. Match boundary conditions at a delta spike

The wavefunction is continuous. Integrating the Schrödinger equation across the spike at $a$ gives

$$
\psi'(a^+)-\psi'(a^-)=\frac{2mU}{\hbar^2}\psi(a).
$$

The jump therefore advances the scaled state through the barrier as

$$
\mathbf{y}(a^+)=J\mathbf{y}(a^-),\qquad
J=\begin{pmatrix}1&0\\2P&1\end{pmatrix}.
$$

## 4. Apply Bloch’s theorem at equivalent points

Bloch periodicity compares the same side of consecutive barriers. Both $\psi(a^+)$ and $\psi'(a^+)$ have the same phase factor $e^{ika}$ relative to the right-hand limits at $0^+$. Equivalently, the state at $0^-$ matches the state at $a^-$ with factor $e^{-ika}$.

The complete cell map is $M=JQ$. The two factors have unit determinant, so if one eigenvalue is $e^{ika}$, the other is $e^{-ika}$. Taking the trace gives

$$
\cos(ka)=\frac{1}{2}\operatorname{tr}(JQ)=\cos x+P\frac{\sin x}{x}.
$$

## 5. Read off the bands

For some real $k$, the right-hand side must lie between $-1$ and $+1$. The allowed intervals are the energy bands. At $x=\pi$ the sine term vanishes, so the corresponding edge stays fixed as $U$ changes at fixed $a$. Its standing wave has nodes at the barriers and therefore a zero slope jump at each node.

[Worked Python example and gap scaling](https://ph7klw76.github.io/SIF3008/Kronig-Penney_Model.html) · [Kronig and Penney’s original paper](https://doi.org/10.1098/rspa.1931.0019)



