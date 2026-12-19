---
title: "The longest sign run of Keiper-Li second differences is exactly 590"
description: "Assuming the Riemann hypothesis and rigorous zero-counting data, the torus problem for the longest run of one sign among the second differences of the Li coefficients has value exactly 590. This closes the bracket from 589 to 592 of Perreault (2026, doi:10.5281/zenodo.24517615): a hybrid one-phase and two-phase dual certificate excludes 591, and a 20,000-zero aligned witness attains 590."
author: "Michaël Perreault"
date: "2026-12-19"
format: "article"
toc: false
header_footer_policy: "all"
footer: "© 2026 Michaël Perreault · CC BY 4.0"
pageof: true
date_footer: "YYYY-MM-DD"
header_title: "Longest sign run of Keiper-Li second differences is 590"
header-includes:
  - \renewcommand{\thetheorem}{T\arabic{theorem}}
  - \floatplacement{figure}{H}
  - \sloppy
---

**Abstract.** Let $c_n=\lambda_{n+1}-2\lambda_n+\lambda_{n-1}$ be the second differences of the Li coefficients, and write $L^{*}_{\mathrm{strict}}$ and $L^{*}_{\mathrm{closed}}$ for the longest window on which the torus sum $F_x$ of the zero formula for $c_n$ is strictly positive, respectively non-negative, over all phases. Perreault [1] proved, assuming the Riemann hypothesis (RH), that $589\le L^{*}_{\mathrm{strict}}\le L^{*}_{\mathrm{closed}}\le592$. We prove that $L^{*}_{\mathrm{strict}}=L^{*}_{\mathrm{closed}}=590$. The upper bound is a finite dual certificate, checked in exact rational arithmetic, that excludes every window of length $591$: it conditions on the phases of the first two zeros and uses a Taylor bound over slabs of the first phase. The lower bound is an explicit witness of length $590$ built from the first $20{,}000$ zeros with an aligned tail, whose smallest value is at least $7.5362389\cdot10^{-8}$. Both bounds use certified zero data (Platt, Platt and Trudgian, the LMFDB [2,3,4]) as named hypotheses. Consequently the longest run of $c_n$ is at most $590$ under RH, and equals $590$ under RH and the linear independence hypothesis $\mathrm{LI}_\theta$ of [1]. A companion Lean 4 development checks the logical assembly of the main theorem over an abstract cosine symbol $\mathrm{cs}$ with the exact rational certificates, RH, and zero-data bounds supplied as named structure hypotheses, while the actual numerical proofs rest on the exact rational Python certificates and an independent Arb cross-check. Version 1.2.0 corrects one statement of version 1.1.0 and clarifies the Lean 4 scope; see the Version history.

**Keywords.** Keiper-Li coefficients; Li criterion; Riemann hypothesis; second differences; sign runs; interval arithmetic; computer-assisted proof.

*Version 1.2.0, 2026-12-19. DOI: https://doi.org/10.5281/zenodo.24982612 (concept DOI).*

```{=latex}
\begingroup\small
This work is licensed under the Creative Commons Attribution 4.0 International License (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/. The accompanying code is MIT-licensed.
\par\endgroup
```

# Introduction {#sec.intro}

This paper settles the one question left open in [1]: the exact value of the torus problem for the longest sign run of the second differences of the Li coefficients. We use the notation of [1] and recall it briefly.

Let $\lambda_n$ be the Li coefficients and put $c_n=\lambda_{n+1}-2\lambda_n+\lambda_{n-1}$ for $n\ge1$. Assume RH. Write the distinct ordinates of the zeros with $\gamma>0$ as $\gamma_1<\gamma_2<\cdots$, with multiplicities $m_k$, and put
$$
\theta_k=2\arctan\frac1{2\gamma_k},\quad w_k=\frac1{\tfrac14+\gamma_k^2},\quad a_k=2m_kw_k,\quad C=\sum_k a_k=2\lambda_1=2+\gamma_E-\log4\pi\approx0.0461914 .
$$
For $K\ge0$ the tail mass is $T_K=\sum_{k>K}a_k=C-\sum_{k\le K}a_k$. Then $c_n=\sum_k a_k\cos(n\theta_k)$. For phases $x=(x_k)$ on the infinite torus put
$$
F_x(j)=\sum_k a_k\cos(j\theta_k+x_k).
$$
A window of length $L$ is the set $\{0,\dots,L-1\}$. Let $L^{*}_{\mathrm{strict}}$ be the largest $L$ for which some $x$ has $F_x(j)>0$ on the whole window, and $L^{*}_{\mathrm{closed}}$ the largest $L$ with $F_x(j)\ge0$ on it. Two symmetries are used throughout: $F_{x+\pi}=-F_x$ (so a run of negative values is the same problem), and moving the window by $s$ replaces $x_k$ by $x_k+s\theta_k$ (so only windows starting at $0$ need be considered). The longest run $L_{\mathrm{RH}}$ of one sign of $c_n$ satisfies $L_{\mathrm{RH}}\le L^{*}_{\mathrm{strict}}\le L^{*}_{\mathrm{closed}}$, and $L_{\mathrm{RH}}=L^{*}_{\mathrm{strict}}$ under $\mathrm{LI}_\theta$ (the numbers $\pi,\theta_1,\theta_2,\dots$ are linearly independent over $\mathbb{Q}$) by Weyl equidistribution [1, Theorem on runs under independence].

**What was known.** Perreault [1] proved $L^{*}_{\mathrm{closed}}\le592$ and exhibited a window of length $589$ with all values positive. Its one-phase dual certificate conditioned on the phase $x_1$ of the first zero only to exclude length $594$ ($L^{*}_{\mathrm{closed}}\le593$), and a short-arc two-phase cover excluded length $593$ ($L^{*}_{\mathrm{closed}}\le592$); the lower bound came from a witness that uses the first $1400$ zeros and an aligned tail.

**Results.** Table 1 summarizes the main results, their hypotheses, and their verification status.

| No. | Statement | Assumes | Status |
|-----|-----------------------------------|-------------------|-----------|
| T1 | $L^{*}_{\mathrm{strict}}=L^{*}_{\mathrm{closed}}=590$, so $L_{\mathrm{RH}}\le590$; and $L_{\mathrm{RH}}=590$ if $\mathrm{LI}_\theta$ holds | RH, (Z1), (Z2) | proved |
| T2 | weighted bound lemma: a finite weight vector excludes an arc of the first phase | RH, (Z1) | proved |
| T3 | no window of length $591$ has $F_x\ge0$ (hybrid one-phase and two-phase dual); so $L^{*}_{\mathrm{closed}}\le590$ | RH, (Z1) | proved, certified |
| T4 | a window of length $590$ with $F_x>0$ exists; so $L^{*}_{\mathrm{strict}}\ge590$ | RH, (Z1), (Z2) | proved, certified |

: Summary of main results, hypotheses, and verification status.

Two ideas close the remaining gap. For the upper bound we condition on the phases of the first **two** zeros over $29$ slabs covering the gap left by $52$ one-phase arcs. Once $x_1$ is in a small slab, the second zero is as strong as the first was, and a second family of weight vectors cuts off an arc of $x_2$. This moves the ceiling from $592$ in [1] ($593$ under one-phase conditioning alone) down to $590$. For the lower bound we use $K=20{,}000$ zeros instead of at most $2000$. The aligned tail loses a curvature term proportional to the tail mass $T_K$, and the loss is $6.06\cdot10^{-6}$ at $K=2000$ but only $2.10\cdot10^{-8}$ at $K=20{,}000$; the optimum margin of length $590$ is positive only once the loss is that small. This moves the floor from $589$ to $590$.

![Closing the bracket of [1] to exact $590$: (a) the bracket $[589,592]$ of [1], which excludes $593$ and $594$, against this paper, whose two-phase dual excludes $591$, so the ceiling is $590$, and whose $20{,}000$-zero witness attains $590$; (b) the best aligned-tail margin at $L=590$ as $K$ grows from $2000$ to $20{,}000$.](figures/fig1_bracket_pinch.png)

<!-- audio-description
Figure 1 has two panels. Panel (a) shows window lengths 589 to 594 on a horizontal axis in two rows. The upper row is the bracket of [1]: 589 is attained, 593 and 594 are excluded in [1], and 590 to 592 are open, drawn as hollow circles. The lower row is this paper: 589 in grey, a green star at 590 marks the witness with margin plus 7.54e-8, and red crosses at 591 to 594 mark the lengths excluded by the two-phase dual, whose largest certified bound q2 is 0.9326, less than 1. Panel (b) is a bar chart of the best aligned-tail margin at length 590 for K equal to 2,000, 5,000, 10,000 and 20,000 zeros: the bars rise from -1.29e-6 through -0.123e-6 and -0.010e-6 to cross zero at +0.0754e-6 as the endpoint tail loss drops from 6.06e-6 to 2.10e-8.
-->

Figure 1 summarizes both halves of this pinch: the integers $590$ to $592$ left open by [1] reduce to the single integer $590$, and the bar chart on the right shows why the positive witness at $L=590$ emerges only once $K$ reaches $20{,}000$.

**Hypotheses on the zero data.** We separate what is proved here from what is read from published, rigorously computed tables of zeros. Throughout, RH is assumed.

- **(Z1)** For $k=1,\dots,2000$ there are explicit rational intervals $I_k$, pairwise disjoint and archived with this paper (Code and data), each containing a zero of odd multiplicity. This is the output of rigorous zero isolation, Platt [2] and Platt and Trudgian [3], and is cross-checked in the LMFDB [4].
- **(Z2)** For $k=1,\dots,20{,}001$ the same tables give ordinates $\gamma_k$ to within $2^{-102}$, each isolated by a sign change of the Hardy function $Z$, so that $[\gamma_k-2^{-102},\gamma_k+2^{-102}]$ contains a zero of odd multiplicity [2,4]; and the list is complete, as checked by a rigorous form of Turing's method: writing $N(T)$ for the number of zeros with $0<\gamma\le T$, counted with multiplicity, $N(\gamma_{20001}-2^{-30})=20{,}000$. The intervals $J_k=[\gamma_k-2^{-30},\gamma_k+2^{-30}]$, which contain the isolating intervals, are pairwise disjoint. Hence the $20{,}000$ zeros below $\gamma_{20001}-2^{-30}$ are simple: each of the $20{,}000$ disjoint intervals holds a zero of odd multiplicity, and the multiplicities add up to $20{,}000$, so each is $1$.

No other unproved input is used. Our own floating-point evaluations of $Z$ with mpmath [5] (Section 5) are a cross-check of the data, not a replacement for it.

# The weighted bound {#sec.weighted}

Let $L\ge1$ and let $\beta=(\beta_0,\dots,\beta_{L-1})$ with $\beta_j\ge0$ and not all zero. Put $S=\sum_j\beta_j$ and $B(\theta)=\sum_j\beta_je^{ij\theta}$, so that $|B(\theta)|\le S$. Then
$$
\sum_j\beta_jF_x(j)=\sum_k a_k\,\mathrm{Re}\bigl(e^{ix_k}B(\theta_k)\bigr).
$$
If this is negative, some $F_x(j)$ is negative, so the window is excluded for both $L^{*}_{\mathrm{strict}}$ and $L^{*}_{\mathrm{closed}}$. This is weak duality.

For (Z1) let $\Theta_k=[\theta^-_k,\theta^+_k]$ be the set of angles $\theta$ of the ordinates in $I_k$, let $w^*_k$ be the lower end of $w$ over $I_k$ (the value at the right end of $I_k$), and let $W=C-2\sum_{k\le2000}w^*_k$, with $C$ replaced by a certified upper bound; one finds $W\le8.84678991389\cdot10^{-4}$. Let $\beta^*_k$ denote an upper bound of $|B|$ over $\Theta_k$. For $k=1,2$ let $b_k\in\mathbb{C}$ and $r_k\ge0$ satisfy $|B(\theta)-b_k|\le r_k$ for all $\theta\in\Theta_k$, so that $B(\Theta_k)$ lies in the disc with centre $b_k$ and radius $r_k$, and put $\mu_k=|b_k|-r_k$, a lower bound of $|B|$ over $\Theta_k$.

```{=latex}
\begin{lemma}[weighted bound]\label{lem:wb}
```
Assume RH, (Z1) and $\mu_1>0$. Let $H$ be any upper bound of $\sum_{k=2}^{2000}2w^*_k\,\beta^*_k+WS$ and put
$$
q=\frac{H}{2w^*_1\mu_1},\qquad \phi_0=-\arg b_1-\pi,\qquad \delta=\frac{2r_1}{\mu_1}.
$$
For every $x$ there is a $\theta\in\Theta_1$ with
$$
\sum_j\beta_jF_x(j)\le2w^*_1\,\mathrm{Re}\bigl(e^{ix_1}B(\theta)\bigr)+H .
$$
Hence if $q<1$ and $|x_1-\phi_0|<\arccos q-\delta$, some $F_x(j)$ with $0\le j<L$ is negative.
```{=latex}
\end{lemma}
```

<!-- statement
id: T2
label: CONDITIONAL
-->

*Proof of Lemma \ref{lem:wb}.* For each $k\le2000$ choose one zero $\rho_k$ in $I_k$ of odd multiplicity; these are distinct zeros because the $I_k$ are disjoint. Its amplitude is $a_{\rho_k}=2m_{\rho_k}w_{\rho_k}\ge2w^*_k$, because $m_{\rho_k}\ge1$ and $w$ decreases in $\gamma$. Write $a_{\rho_k}=2w^*_k+e_k$ with $e_k\ge0$. Every zero not chosen contributes mass $r\ge0$ to $C$, and $\sum_ke_k+r=C-2\sum_{k\le 2000}w^*_k=W$ (using the certified upper bound for $C$ only makes $W$ larger).

Each term $a\,\mathrm{Re}(e^{ix}B(\theta))$ is at most $a|B(\theta)|\le aS$. The unchosen zeros and the excesses $e_k$ therefore add at most $WS$. For $2\le k\le2000$ the base amplitude $2w^*_k$ adds at most $2w^*_k\beta^*_k$. For $k=1$ the base amplitude adds $2w^*_1\mathrm{Re}(e^{ix_1}B(\theta))$ with $\theta=\theta_{\rho_1}\in\Theta_1$. This proves the displayed inequality. Since $H$ bounds a sum of nonnegative terms, $H\ge0$ and $q\ge0$.

Write $B(\theta)=|B(\theta)|e^{i\psi}$ and $\phi=-\psi-\pi$, so that $\mathrm{Re}(e^{ix_1}B(\theta))=-|B(\theta)|\cos(x_1-\phi)$. Since $|B(\theta)-b_1|\le r_1<|b_1|$, the angle between $B(\theta)$ and $b_1$ is at most $\arcsin(r_1/|b_1|)\le\frac\pi2\,r_1/\mu_1\le\delta$, so $\phi$ lies within $\delta$ of $\phi_0$ modulo $2\pi$. If $q<1$ and $|x_1-\phi_0|<\arccos q-\delta$, then $|x_1-\phi|<\arccos q$ modulo $2\pi$, so $\cos(x_1-\phi)>q\ge0$. As $|B(\theta)|\ge \mu_1>0$, this gives $2w^*_1\mathrm{Re}(e^{ix_1}B(\theta))<-2w^*_1\mu_1q=-H$, so the right side of the displayed inequality is negative. Since $\beta_j\ge0$, some $F_x(j)<0$. $\square$

**Conditioning on one phase is not enough for $591$.** Phase 1 of the next section shows what one phase can do: $52$ weight vectors with largest bound $q_1^{\mathrm{up}}=0.998358299342<1$ on $q$ each exclude an arc of $x_1$. Those arcs do not cover the circle at $L=591$, and the remaining part of the circle is handled by conditioning on $x_2$ as well.

# The hybrid dual certificate for $L=591$ {#sec.dual}

The first phase $x_1$ is treated by $52$ one-phase arcs (Phase 1, Lemma \ref{lem:wb}) and, where they do not reach, by $29$ slabs of the circle (Phase 2).

**Phase 1.** For each of $52$ integer weight vectors, with entries nonnegative integers over $2^{50}$, Lemma \ref{lem:wb} gives an open arc of $x_1$ on which some window value is negative, provided the certified upper bound $q_1^{\mathrm{up}}$ of $q$ is below $1$. The largest such bound is $0.998358299342$. The arc is $(\phi_{\mathrm{hi}}+\delta-a_{\mathrm{lo}}+\epsilon,\ \phi_{\mathrm{lo}}-\delta+a_{\mathrm{lo}}-\epsilon)$, where $\phi_{\mathrm{lo}},\phi_{\mathrm{hi}}$ enclose $\phi_0$, $\delta=2r_1/\mu_1$, $a_{\mathrm{lo}}$ is a lower bound of $\arccos q_1^{\mathrm{up}}$ and $\epsilon=2^{-90}$. Every $x_1$ in this arc has $|x_1-\phi_0|<a_{\mathrm{lo}}-\delta\le\arccos q-\delta$.

**Phase 2: slabs.** A slab is an interval $[c_1-h_1,c_1+h_1]$ of $x_1$ with $h_1\le1$. For every vector $\beta$ attached to the slab we need an upper bound of the first-zero term over the whole slab. Write $x_1=c_1+t$ with $|t|\le h_1$, and let $B=B(\theta_{\rho_1})$; its real and imaginary parts lie in $\mathrm{Re}\,b_1\pm r_1$ and $\mathrm{Im}\,b_1\pm r_1$. Put
$$
u_1=\cos c_1\,\mathrm{Re}B-\sin c_1\,\mathrm{Im}B,\qquad v_1=\sin c_1\,\mathrm{Re}B+\cos c_1\,\mathrm{Im}B,
$$
enclosed in intervals from these. Then $\mathrm{Re}(e^{i(c_1+t)}B)=u_1\cos t-v_1\sin t$, and since $|\cos t-1|\le t^2/2\le h_1^2/2$ and $|\sin t|\le h_1$,
$$
R_1:=\sup_{|t|\le h_1}\mathrm{Re}\bigl(e^{i(c_1+t)}B\bigr)\le u_1+|u_1|\frac{h_1^2}2+|v_1|\,h_1 ,
$$
taken at the upper end of the enclosure of $u_1$ and the largest $|v_1|$. This is the Taylor bound. It uses $h_1\le1$: then $1-h_1^2/2>0$, so $u+|u|h_1^2/2$ increases with $u$ and its upper end is attained at the upper end of $u_1$.

The first-zero term is $a_{\rho_1}R$ with $a_{\rho_1}\ge2w^*_1$ and $R\le R_1$. If $R_1<0$ then $a_{\rho_1}R\le2w^*_1R_1$ (the larger amplitude only makes it more negative). If $R_1\ge0$ we use the upper end $w_1^{\mathrm{hi}}$ of $w$ over $I_1$ and write $a_{\rho_1}R_1\le2w_1^{\mathrm{hi}}R_1+e_1S$, the excess $e_1S$ being already inside $WS$. In both cases
$$
U_1=2w_{1,\mathrm{use}}R_1,\qquad w_{1,\mathrm{use}}=\begin{cases}w^*_1&R_1<0,\\ w^{\mathrm{hi}}_1&R_1\ge0,\end{cases}
$$
bounds the first-zero term for every $x_1$ in the slab.

Now condition on $x_2$. Put $H_2=U_1+\sum_{k=3}^{2000}2w^*_k\beta^*_k+WS$. As in the proof of Lemma \ref{lem:wb}, for every $x$ in the slab there is a $\theta\in\Theta_2$ with
$$
\sum_j\beta_jF_x(j)\le H_2+2w^*_2\,\mathrm{Re}\bigl(e^{ix_2}B(\theta)\bigr)=H_2-2w^*_2|B(\theta)|\cos(x_2-\phi),
$$
where $\phi=-\arg B(\theta)-\pi$; the excess $e_2=a_{\rho_2}-2w^*_2\ge0$ of the second amplitude adds at most $e_2S$, which again belongs to $WS$. Here $H_2$ may be negative. Let $\mu_2=|b_2|-r_2>0$, let $U_2$ be a number with $U_2>|b_2|+r_2$, and put
$$
q_2^{\mathrm{up}}=\frac{H_2}{2w^*_2\mu_2}\ \text{if } H_2\ge0,\qquad q_2^{\mathrm{up}}=\frac{H_2}{2w^*_2U_2}\ \text{if } H_2<0 .
$$
If $\cos(x_2-\phi)>q_2^{\mathrm{up}}$, the right side above is negative: for $H_2\ge0$ because $|B(\theta)|\ge \mu_2$, and for $H_2<0$ because $|B(\theta)|\cos(x_2-\phi)\ge0>H_2/(2w^*_2)$ when the cosine is nonnegative and $|B(\theta)|\cos(x_2-\phi)>U_2\cos(x_2-\phi)>H_2/(2w^*_2)$ when it is negative. If $q_2^{\mathrm{up}}\le-1$ and $H_2<0$, the last argument applies to every $x_2$ (with $\cos(x_2-\phi)\ge q_2^{\mathrm{up}}$ in place of the strict inequality), so the slab and the vector exclude the whole circle. Otherwise, with $\phi_2=-\arg b_2-\pi$ and $\delta_2=2r_2/\mu_2$, the angle argument of Lemma \ref{lem:wb} shows that they exclude the open arc $|x_2-\phi_2|<\arccos q_2^{\mathrm{up}}-\delta_2$. The lower bound of $\arccos q=\mathrm{atan2}(\sqrt{1-q^2},q)$ uses that it increases with $\sqrt{1-q^2}$ for $q\ge0$ and decreases with it for $q<0$, so for $q_2^{\mathrm{up}}<0$ the upper bound of the square root is used.

A slab is *solved* when the $x_2$ arcs of its vectors cover the whole circle (checked as an exact rational cover with shifts by multiples of $2\pi$); then the open interval $(c_1-h_1+\epsilon,c_1+h_1-\epsilon)$ of $x_1$ is excluded for all $x_2,x_3,\dots$.

```{=latex}
\setcounter{theorem}{2}
\begin{theorem}[no window of length 591]\label{thm:T3}
```
Assume RH and (Z1). For every $x$, $\min_{0\le j\le590}F_x(j)<0$. Hence $L^{*}_{\mathrm{closed}}\le590$, and so $L_{\mathrm{RH}}\le L^{*}_{\mathrm{strict}}\le L^{*}_{\mathrm{closed}}\le590$.
```{=latex}
\end{theorem}
```

<!-- statement
id: T3
label: CONDITIONAL
certificate: data/cert_2phase_L591.json
-->

*Proof of Theorem \ref{thm:T3}.* The $52$ phase-one arcs and the $29$ solved slab intervals together cover the circle of $x_1$ (global chain of length $45$, smallest overlap $6.0\cdot10^{-4}$ radians; smallest overlap among the $x_2$ arcs of a slab $4.756\cdot10^{-4}$ radians). For $x_1$ in a phase-one arc Lemma \ref{lem:wb} gives a negative $F_x(j)$. For $x_1$ in a solved slab and any $x_2$, the Phase 2 bound gives a negative $F_x(j)$. Since $F_{x}$ for a window starting at $s$ equals $F_{x'}$ on the window at $0$ with $x'_k=x_k+s\theta_k$, all windows of length $591$ are excluded. The finite inequalities of Phase 1 and Phase 2 are verified by the certificate C2, a script in exact integer and rational arithmetic described in Section 4, with the largest second-phase bound $q_2^{\mathrm{up}}=0.932638313849$ and $W\le8.84678991389\cdot10^{-4}$. $\square$

**Why the second phase helps.** On a slab the first-zero term is bounded by the number $U_1$, so the second zero carries its full amplitude $2w^*_2$ against $H_2$. Because $w^*_2$ is of the same order as $w^*_1$, the second condition is about as effective as the first, and $29$ slabs with $696$ vectors suffice.

# Exact rational arithmetic {#sec.exact}

The certificate C2 for length $591$ is a script that uses only Python integers and exact rational arithmetic. Fixed-point numbers have $P=160$ bits; $\pi$ is computed by Machin's formula with an enclosure $[\pi_{\mathrm{lo}},\pi_{\mathrm{hi}}]$ satisfying $4(\pi_{\mathrm{hi}}-\pi_{\mathrm{lo}})<\epsilon$ (an assertion in the script); $\epsilon=2^{-90}$. The weight vectors are integers over $2^{50}$. The slab half-width assertion $h_1\le1$ is also in the script. Sines, cosines, logarithms and arctangents are enclosed by integer series with explicit remainders. No floating-point number enters a certified inequality.

The script is built so that every division is by a certified positive lower bound; the circle-cover check shifts arcs by $m\cdot2\pi$ for $m\in\{-2,\dots,2\}$ with exact rationals; and the sign of $R_1$ and of $H_2$ decides which end of an interval is used, as in Section 3.

# The aligned witness for length 590 {#sec.witness}

We now construct $x$ with $F_x(j)>0$ for $0\le j\le589$. Let $L=590$, $\kappa=(L-1)/2=294.5$ and $K=20{,}000$.

```{=latex}
\begin{lemma}[aligned tail]\label{lem:tail}
```
Assume RH, let $K\ge1$ and let $\theta_{\mathrm{up}}\ge\theta_k$ for all $k>K$ with $(L-1)\theta_{\mathrm{up}}\le2\pi$. Choose $x_k=-\kappa\theta_k$ for $k>K$. Then for $0\le j\le L-1$,
$$
F_x(j)\ge\sum_{k\le K}a_k\cos(j\theta_k+x_k)+T_K\cos\bigl(|j-\kappa|\theta_{\mathrm{up}}\bigr).
$$
```{=latex}
\end{lemma}
```

<!-- statement
id: L1
label: CONDITIONAL
-->

*Proof of Lemma \ref{lem:tail}.* For $k>K$ the term is $a_k\cos((j-\kappa)\theta_k)$ and $|j-\kappa|\theta_k\le\kappa\theta_{\mathrm{up}}\le\pi$. Cosine decreases on $[0,\pi]$ and is even, so $\cos((j-\kappa)\theta_k)\ge\cos(|j-\kappa|\theta_{\mathrm{up}})$. Summing with weights $a_k\ge0$ over $k>K$ gives the factor $T_K$. $\square$

**Data.** By (Z2), the zeros $k>K=20{,}000$ lie at $\gamma\ge\gamma_{20001}-2^{-30}$ (completeness), so $\theta_k\le\theta_{\mathrm{up}}$ with $\theta_{\mathrm{up}}\le5.5410458544\cdot10^{-5}$. The tail mass satisfies $T_K\ge1.58085814609\cdot10^{-4}$, from the certified upper bound for $\sum_{k\le K}a_k$ (the amplitudes $a_k=2w_k$ of the first $20{,}000$ zeros are exact since these zeros are simple). Then $(L-1)\theta_{\mathrm{up}}\ll2\pi$, so Lemma \ref{lem:tail} applies and the tail loses at most $T_K(1-\cos(\kappa\theta_{\mathrm{up}}))\approx T_K(\kappa\theta_{\mathrm{up}})^2/2=2.10\cdot10^{-8}$ at the window ends.

**The witness.** The phases $y_k$ for $k\le20{,}000$ are dyadic rationals with denominator $2^{45}$, archived with this paper (Code and data). They were found by minimising the worst value of $F_x$ over the window with the aligned tail: a first-order search started from random phases (L-BFGS) reached margin $+2.88\cdot10^{-8}$, and $33$ steps of a sequential linear programme with a trust region (HiGHS) raised it to $+7.54015615\cdot10^{-8}$. Search is not part of the proof; only the final phases are.

**The basin and the comb.** The search converges to the basin $(x_1,x_2,x_3)\approx(4.222,4.904,4.109)$ (or its window reflection $x'_k=-x_k-(L-1)\theta_k$, which gives approximately $(4.391,4.770)$ for the first two). In this basin $F_x$ on the window is an equiripple comb of seven troughs, at $j\in\{77,156\text{ to }157,247\text{ to }248,339,430,508\text{ to }509,589\}$, all at height within $4\cdot10^{-11}$ of each other (Table 3), the Chebyshev equioscillation pattern of a function pushed to its extreme under a fixed budget of mass.

**Why $K=2000$ was not enough.** With $K=2000$ the tail mass $T_{2000}$ is much larger than $T_{20000}$, and the curvature loss at the endpoints is $6.06\cdot10^{-6}$, larger than the gain from the comb. The best aligned margin by $K$ is $-1.29\cdot10^{-6}$ ($K=2000$), $-1.23\cdot10^{-7}$ ($K=5000$), $-1.02\cdot10^{-8}$ ($K=10{,}000$), $+2.88\cdot10^{-8}$ ($K=20{,}000$, first-order search) and $+7.54\cdot10^{-8}$ after the trust-region refinement. A search for $L=590$ at $K=2000$ therefore reports a negative margin even though the pattern is already the right one. A warm start from the length-$589$ basin of [1] stalls at $-1.286\cdot10^{-5}$ and does not reach this basin.

![Certified data for both bounds: (a) the aligned-tail lower bound of $F_x(j)$ at $L=590$, with seven equiripple troughs at $+7.54\cdot10^{-8}$; (b) the $L=591$ cover of the first-phase circle $0\le x_1<2\pi$, where $29$ two-phase slabs close the remaining $20\%$ with $q_2^{\mathrm{up}}\le0.9326$.](figures/fig2_witness_and_dual.png)

<!-- audio-description
Figure 2 has two panels built directly from the certified data files. Panel (a) plots the certified L=590 aligned-tail bound F_x(j) for j from 0 to 589: the curve stays strictly positive with seven arches peaking between 0.013 and 0.028 and seven green dots at the equiripple troughs near zero; the legend gives the minimum +7.536e-8 at j=509. Panel (b) plots the L=591 cover of the first-phase circle, x1 from 0 to 2pi: light blue regions show the rest of the circle, about 80 percent, covered by 52 one-phase arcs, and 29 teal bars cover the remaining gap from about 3.63 to 4.91 radians with certified upper bounds q2 up to 0.9326, below the dashed crimson threshold at 1.
-->

Figure 2 displays the certified objects on both sides of the boundary: the seven-trough equiripple witness at $L=590$ (left) and the 29 two-phase slabs closing the remaining $20\%$ of the $x_1$ circle at $L=591$ with a $6.7\%$ safety margin below $q_2^{\mathrm{up}}=1$ (right).

```{=latex}
\begin{theorem}[a window of length 590]\label{thm:T4}
```
Assume RH, (Z1) and (Z2). There are phases $x$ with $F_x(j)>0$ for $0\le j\le589$. Hence $L^{*}_{\mathrm{strict}}\ge590$ and, with T3, $L^{*}_{\mathrm{strict}}=L^{*}_{\mathrm{closed}}=590$.
```{=latex}
\end{theorem}
```

<!-- statement
id: T4
label: CONDITIONAL
certificate: data/cert_c1_L590_K20000.json
-->

*Proof of Theorem \ref{thm:T4}.* Take $y$ as above for $k\le20{,}000$ and $x_k=-\kappa\theta_k$ for $k>20{,}000$. By Lemma \ref{lem:tail}, $F_x(j)\ge M_j:=\sum_{k\le K}a_k\cos(j\theta_k+y_k)+T_K^{-}\cos(|j-\kappa|\theta_{\mathrm{up}})$ where $T_K^-$ is the certified lower end. For each $j=0,\dots,589$ the certificate C1, a script in exact rational arithmetic for the length $590$ window (Table 4), evaluates $M_j$ as an exact rational lower bound: the $590\times20{,}000$ cosines are enclosed by rational series with remainder bounds, using the phases exactly, and the angles $\theta_k$ by rational enclosures of the isolating intervals (the amplitude and angle uncertainty of each of the first $20{,}000$ zeros is carried into the lower bound). The smallest certified value is $M_{509}\ge7.5362389\cdot10^{-8}>0$. Hence $F_x(j)>0$ on the window. $\square$

*Proof of T1.* T3 gives $L^{*}_{\mathrm{closed}}\le590$ and T4 gives $L^{*}_{\mathrm{strict}}\ge590$; together with $L^{*}_{\mathrm{strict}}\le L^{*}_{\mathrm{closed}}$, $L^{*}_{\mathrm{strict}}=L^{*}_{\mathrm{closed}}=590$. The statement about $L_{\mathrm{RH}}$ is T1 of [1]: $L_{\mathrm{RH}}\le L^{*}_{\mathrm{strict}}$ always, and $L_{\mathrm{RH}}=L^{*}_{\mathrm{strict}}$ under $\mathrm{LI}_\theta$. $\square$

**The Hardy-Z cross-check.** For each of the $20{,}001$ zeros of (Z2) the certificate C1 also evaluates $Z(\gamma_k-2^{-30})$ and $Z(\gamma_k+2^{-30})$ with mpmath [5] at $30$ digits and finds opposite signs. These floating-point evaluations are not rigorous and the proof does not use them: the simplicity of the zeros, which makes the amplitudes $a_k$ of the first $20{,}000$ zeros exact, follows from (Z2) alone. They agree with the isolation recorded in [2,4].

# The frontier {#sec.frontier}

Table 2 lists the status of each length near the optimum.

| $L$ | status | evidence |
|---|---|---|
| 589 | attained (lower bound) | witness of [1], $K=1400$, margin $+5.472\cdot10^{-5}$ |
| 590 | **exact optimum** | aligned witness, $K=20{,}000$, margin $+7.5362389\cdot10^{-8}$ |
| 591 | impossible | hybrid dual (T3), 52 one-phase arcs + 29 two-phase slabs (748 vectors) |
| 592 | impossible | two-phase dual, largest dual sum $-9.95\cdot10^{-5}$ |
| 593 | impossible | two-phase dual, largest dual sum $-1.73\cdot10^{-4}$ (also excluded in [1]) |
| 594 | impossible | one-phase dual, largest dual sum $-2.58\cdot10^{-5}$ (also excluded in [1]; superseded by T3) |

: Status of the window lengths $589,\dots,594$ under RH and the zero data.

A single certificate for $591$ already implies $592$ to $594$, since a longer window contains a window of length $591$. For $592$ to $594$ the largest dual sum is the largest value over all phases $x$ of the certified upper bound of $\sum_j\beta_jF_x(j)$; a negative value excludes the length.

\newpage

**The smallest certified values.** Table 3 lists the ten smallest certified lower bounds of $F_x(j)$ on the length $590$ window.

| $j$ | bound $/10^{-8}$ | $j$ | bound $/10^{-8}$ |
|---|---|---|---|
| 509 | 7.536238 | 247 | 7.538101 |
| 508 | 7.536258 | 248 | 7.538118 |
| 430 | 7.537104 | 156 | 7.539024 |
| 589 | 7.537560 | 157 | 7.539054 |
| 339 | 7.538077 | 77 | 7.539270 |

: Ten smallest certified values of $F_x(j)$ for $0\le j\le589$, which differ by less than $4\cdot10^{-11}$.

These ten values sit at the seven equiripple troughs of the length-$590$ witness and lie strictly above zero.

# Remarks {#sec.remarks}

**What is new.** Relative to [1], the upper bound drops from $592$ to $590$ (from $593$ under one-phase conditioning alone) and the lower bound rises from $589$ to $590$ because of two changes of method and nothing else: full slab-based two-phase conditioning in the dual, and $20{,}000$ zeros in the witness. The structure of the proof is that of [1].

**What is not proved.** The statement $L_{\mathrm{RH}}=590$ needs $\mathrm{LI}_\theta$, which is unknown. Without it, the result is $L_{\mathrm{RH}}\le590$ (under RH and (Z1)); the lower bound $L_{\mathrm{RH}}\ge590$ is not asserted. RH is assumed throughout. The zero data (Z1) and (Z2) come from published rigorous computation; we did not recompute zero counts.

**Limits of the method.** The lower bound uses $20{,}000$ zeros. Adding more zeros can only enlarge the margin at length $590$ but cannot make length $591$ feasible, because T3 excludes it.

# Machine-checked Lean 4 verification {#sec.lean4 .unnumbered}

The folder `lean/` holds a Lean 4 development (library `KeiperLiRun`). It uses Lean v4.36.0 with the core library only, without Mathlib. It contains no `sorry`, no `native_decide` and no axiom of its own: every theorem depends at most on the standard axioms `propext`, `Classical.choice` and `Quot.sound`, and the independent kernel replay checker `leanchecker` accepts every module.

*Scope of the Lean 4 check.* The Lean development checks only the logical assembly of T1 over an abstract linearly ordered field (with the rationals as an instance) and an abstract cosine symbol $\mathrm{cs}$, taking the exact rational certificates, RH, and the zero-data bounds as named structure hypotheses. The actual numerical proofs of Theorems T3 and T4 rest on the exact rational Python certificates (C1 and C2) and the independent Arb cross-check (Section 4 and Appendix: reproduction), not on Lean.

*What is checked.* For the window sum $F_x(j)=\sum_{k<m}a_k\,\mathrm{cs}(j\theta_k+x_k)$ with an abstract function $\mathrm{cs}$ in place of the cosine: weak duality, that non-negative weights $\beta_j$ whose dual sum is negative force $F_x(j)<0$ for some $j$ in the window (`dual_identity`, `weak_duality`), with the per-zero upper bounds $U_k$ of the weighted bound lemma and the shape of T2 (`dual_exclusion`, `t2_exclusion`); the soundness of the chain test for a cover of an interval by overlapping arcs (`chain_sound`, `cover_of_check`) and the invariance of $F_x$ under a period shift of the first phase (`shift_phase`); the exclusion of length $591$ from a cover of the first phase by arcs that each carry a dual certificate, which gives a window index with $F_x(j)<0$ and so excludes $F_x\ge0$ as well as $F_x>0$ (`no_window_591`); the aligned-tail bound $\sum_ka_k\,\mathrm{cs}(d\theta_k)\ge(\sum_ka_k)\,\mathrm{cs}(|d|\theta_{\mathrm{up}})$ for $|d|\theta_{\mathrm{up}}\le\pi$ (`tail_sum`) and the positivity of the aligned witness on a window of length $590$ (`witness_590`); and the final equivalence, that a phase vector with $F_x>0$ on a window of length $L$ exists if and only if $L\le590$ (`L_star`).

*What is assumed.* The development does not check the analysis or the numerics. Every numerical input is a field of a Lean structure, that is, a named hypothesis: in `Cert591`, the periodicity of $\mathrm{cs}$ under the shift offsets (`per`), the cover of the circle by the arcs (`cover`) and, on each arc, the existence of the dual weights and of the bounds $U_k$ with negative sum (`dual`), which is where the two-phase conditioning, the Taylor bound over slabs and the exact rational certificate C2 enter; in `CosFacts`, that $\mathrm{cs}$ is even and non-increasing on $[0,\pi]$ (`even`, `anti`); and in `Witness`, the frequency bounds and the certified head margin of C1 (`margin`). RH, the zero data (Z1) and (Z2), the Hardy $Z$ checks, the interval arithmetic and the certificate files are not checked in Lean, and the step from T1 to $L_{\mathrm{RH}}$ under $\mathrm{LI}_\theta$ is not formalized.

To check, run `lake build` in `lean/` and then `lake env leanchecker` on the seven modules, as described in `lean/README.md`. The Lean development changes no theorem, constant or threshold of the paper.

# Code and data {#sec.code .unnumbered}

The code and data are archived at https://github.com/mik-tf/keiper-li-exact-run-length (DOI: 10.5281/zenodo.24982612). Table 4 lists, for each certificate, its script in `code/`, its input and output files in `data/`, and their hashes.

| item | $L=591$ certificate (C2) | $L=590$ certificate (C1) |
|---|---|---|
| script | `certify_2phase_L591.py` | `certify_c1_L590.py` |
| zero file | `z2000.json` ($2000$ zeros) | `z20001_lmfdb.txt` |
| zero file hash | `22b58dc39aec6048` | `30756d1fe530a84a` |
| inputs | `vectors_2phase_L591.json` (`f07e9f86cf4f9df8`) | `witness_590_K20000.json` (`62eb40fbb79bbaa1`) |
| script hash | `6808ce9772c44d15` | `590440c84388aaf6` |
| result hash | `cert_2phase_L591.json` (`97bc8bb8111d2237`) | `cert_c1_L590_K20000.json` (`6bce71838caadda4`) |
| arithmetic | integers and fractions, $P=160$ bits | rational sums, witness phases over $2^{45}$ |
| outcome | PASS, $748$ vectors, $0$ errors | PASS, margin $\ge7.5362389\cdot10^{-8}$ |

: Summary of the two exact rational certificates; each hash is the first 16 hex digits of a SHA-256.

# Appendix: reproduction {#sec.appb .unnumbered}

Python 3 and `mpmath` [5] (the $L=591$ script uses only the standard library); for the Arb cross-check, `python-flint` [7]. From the paper folder:

- C2, no window of length $591$ (about $30$ s): `python3 code/certify_2phase_L591.py data/z2000.json data/vectors_2phase_L591.json OUT/cert_2phase_L591.json --jobs 16`. The last line printed is the status; the stored record is `data/cert_2phase_L591.json`.
- C1, window of length $590$ (about $4$ minutes, dominated by the $20{,}001$ Hardy $Z$ checks): `python3 code/certify_c1_L590.py data/z20001_lmfdb.txt data/witness_590_K20000.json OUT/cert_c1_L590_K20000.json --jobs 16`. The last line printed is the status; the stored record is `data/cert_c1_L590_K20000.json`. With `--skip-hardy` only the exact sums are re-run, about $20$ s; the output states the minimum margin $+0.000000075362389$ at $j=509$.

An independent cross-check of C1 recomputes every $M_j$ in Arb ball arithmetic [6] through `python-flint` [7] at 128 bits, a code path separate from the rational series of `certify_c1_L590.py`: `python3 code/arb_crosscheck_c1_L590.py data/z20001_lmfdb.txt data/witness_590_K20000.json data/cert_c1_L590_K20000.json --json OUT/arb_crosscheck_c1_L590.json` (a few seconds; stored record `code/arb_crosscheck_c1_L590.json`). All $590$ lower ends are positive, the smallest is $7.537785\cdot10^{-8}$, and on the ten smallest certified indices the two lower bounds agree to within about $2.1\cdot10^{-11}$, each Arb value lying above the certificate value. The Arb minimum is at $j=508$, not $j=509$: the certificate values there differ by only $2\cdot10^{-13}$, well below the offsets between the two methods.

The $Z$ check evaluates the Hardy function at $\gamma_k\pm2^{-30}$ in floating point; it is a cross-check of (Z2), and neither the exact sums of C1 nor T4 depend on it.

# Use of AI {#sec.ai .unnumbered}

Claude (Anthropic) and Gemini (Google) were used in December 2026, under the author's direction, for exploratory computation, derivations, code, figures, checks, literature search and drafting.

# References {#sec.refs .unnumbered}

[1] M. Perreault, *The longest sign run of Keiper-Li second differences: a torus problem and its dual*, Zenodo (v1.3.2, concept DOI), https://doi.org/10.5281/zenodo.24517615.

[2] D. J. Platt, *Isolating some non-trivial zeros of zeta*, Math. Comp. 86 (2017), 2449-2467. https://doi.org/10.1090/mcom/3198.

[3] D. J. Platt and T. S. Trudgian, *The Riemann hypothesis is true up to $3\cdot10^{12}$*, Bull. London Math. Soc. 53 (2021), 792-797. https://doi.org/10.1112/blms.12460.

[4] The LMFDB Collaboration, *The L-functions and Modular Forms Database*, zeros of the Riemann zeta function, https://www.lmfdb.org/zeros/zeta/

[5] The mpmath development team, *mpmath: a Python library for arbitrary-precision floating-point arithmetic*, https://mpmath.org

[6] F. Johansson, *Arb: efficient arbitrary-precision midpoint-radius interval arithmetic*, IEEE Trans. Comput. 66 (2017), 1281-1292. https://doi.org/10.1109/TC.2017.2690633.

[7] The FLINT team, *python-flint: Python bindings for FLINT and Arb*, https://github.com/flintlib/python-flint

# Version history {#sec.hist .unnumbered}

**Version 1.2.0 (19 December 2026).** Corrected the cited upper bound from [1] (version 1.3.2) in the Abstract, Introduction, Figure 1, Table 2, Remarks, companion introduction, and metadata from $593$ to $592$ (noting that $593$ was the initial one-phase bound of [1] before its version 1.3 short-arc two-phase bound of $592$). Clarified in the Abstract, Lean 4 section, companion introduction, and README that the Lean 4 development checks the logical assembly over an abstract cosine symbol $\mathrm{cs}$ with the exact rational certificates, RH, and zero-data bounds supplied as named structure hypotheses, while the actual numerical proofs rest on the exact rational Python certificates and the independent Arb cross-check. Standardized Markdown table captions and reference DOI formatting. No theorem, constant, threshold, or certificate of this paper changes.

**Version 1.1.0 (12 December 2026).** A machine-checked Lean 4 development of the logical assembly of the main theorem from the certified inequalities was added in the folder `lean/`; the Lean section is new and describes what it checks and what it assumes, and the abstract gains one sentence. No theorem, constant or threshold changes. The front matter is ordered Abstract, Keywords, Version line. The results table and certificate fields now state the hypotheses each result rests on, and each proof names the statement it proves. The weighted bound lemma is stated over the set $\Theta_1$ of angles, using a disc bound. Hypothesis (Z2) now carries the isolation of the zeros, from which their simplicity follows, and the floating-point Hardy $Z$ evaluations are a cross-check only. The archive link and DOI are given beside the code description, file names are listed in the Code and data section, the figures are redrawn with typeset labels, and an independent Arb cross-check of C1 is added (Appendix: reproduction).

**Version 1.0.1 (8 December 2026).** The concept DOI is stamped in the version line. No theorem, constant or threshold changes.

**Version 1.0.0 (8 December 2026).** First public release.
