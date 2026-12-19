---
title: "How long can a sign run last? Introductory text to The longest sign run of Keiper-Li second differences is exactly 590"
description: "An introduction, without needing the formulas, to the exact value 590 for the longest sign run of the second differences of the Li coefficients: why the answer was stuck between 589 and 592, and how two changes of method pinned it down."
author: "Michaël Perreault"
date: "2026-12-19"
format: "article"
toc: false
header_footer_policy: "all"
footer: "© 2026 Michaël Perreault · CC BY 4.0"
pageof: true
date_footer: "YYYY-MM-DD"
header_title: "How long can a sign run last?"
---

**Abstract.** This is an introductory text to the research paper *The longest sign run of Keiper-Li second differences is exactly 590*. It explains what the question is, why it stayed open, and what finally closed it. It assumes no formulas. Everything below is conditional on the Riemann hypothesis, as in the paper.

**Keywords.** Keiper-Li coefficients; Riemann hypothesis; sign runs; computer-assisted proof.

*Version 1.2.0, 2026-12-19. Concept DOI: https://doi.org/10.5281/zenodo.24982612. This text is licensed under CC BY 4.0.*

# The question {#sec.question}

The Riemann hypothesis says that all the non-trivial zeros of the zeta function lie on one vertical line. A well-known equivalent form, due to Keiper and Li, is a statement about a sequence of numbers, the Li coefficients, that should never be negative if the hypothesis is true. Taking the coefficients one step at a time, one can look at how fast they change, and at how fast that change changes. These are the *second differences*.

The second differences go up and down in a wavy pattern, because each zero of zeta contributes one smooth wave, and the sequence is their sum. A natural question is how long the sequence can stay on one side of zero before it must cross. Under the Riemann hypothesis the answer is a definite whole number: the longest run of one sign. Perreault [Per26] showed that this number is at most 592, and that runs of length 589 do occur.

# Why not just compute it? {#sec.compute}

The waves have frequencies that are, as far as anyone knows, unrelated to each other. That means that over a long enough stretch the waves line up in every possible way. Asking for the longest run of one sign is then the same as asking: if I may choose the starting position of every wave freely, how long a stretch can I make positive? This is the *torus problem*, because a list of free starting positions is a point on a high-dimensional torus. If the frequencies really are unrelated (an unproved but natural hypothesis), the torus problem and the original question have the same answer.

The torus problem has two sides. To show that a length is possible, one must find starting positions that work, and check them. To show that a length is impossible, one needs a proof that no starting positions work. In [Per26], a witness gave 589 and dual proofs excluded 594 (with one phase) and 593 (adding a short two-phase cover), leaving 589 to 592 open.

# Two changes that closed the gap {#sec.changes}

**Taking the ceiling down, from 592 to 590.** The proof against a given length works by finding a weighted average of the sequence that must be negative whatever the starting positions are. Such an average cannot exist unless the waves are forced into a bad combination. Fixing only the starting position of the strongest wave, the first zero, and averaging over the others rules out 594 (leaving at most 593), and a short two-phase refinement in [Per26] ruled out 593 (leaving at most 592). Neither is enough at length 591: for a whole range of positions of the first wave, no single average works.

The new idea is to fix the starting position of the second wave as well. Cut the possible positions of the first wave into thin slices. On each slice the first wave can be bounded by a single number, with a small and explicit error. Then the second wave, which is almost as strong as the first, plays the role the first one played before, and a second family of averages rules out its positions. Together, 52 averages for the first wave and 29 slices with 696 averages for the second cover every possibility, so no stretch of length 591 can stay positive.

**Taking the floor up, from 589 to 590.** The witness needs enough zeros. Each zero added to the list lets the search shape the pattern a little better, and the leftover waves (all the zeros not on the list) can be lined up so they cost as little as possible. That leftover cost shrinks as the list grows. With 2,000 zeros it was about six millionths, which was larger than the room available at length 590. With 20,000 zeros it is about a fifty-millionth, and the room is slightly bigger than the cost.

At the best starting positions the sequence over the stretch touches zero at seven places, as evenly as a well-tuned guitar string touches its nodes. The smallest value anywhere on the stretch is positive, though tiny: a little over seven in a hundred million. That is why the earlier searches with fewer zeros, and a search that started from the old 589 pattern, always ended slightly below zero.

![Closing the 589 to 592 bracket of Perreault (2026) to exact 590: (a) how the 20,000-zero witness raises the floor from 589 to 590 while the two-phase dual moves the smallest excluded length from 593 to 591; (b) why the best margin at length 590 turns positive only at 20,000 zeros.](figures/fig1_bracket_pinch.png)

<!-- audio-description
Figure 1 has two panels. Panel (a) shows window lengths 589 to 594 on a horizontal axis in two rows. The upper row is Perreault (2026): 589 is reached by a 1,400-zero witness, 590 to 592 are hollow circles left open, and 593 and 594 are red crosses excluded there. The lower row is this paper: the grey dot at 589 moves to a green star at 590 (margin +7.54e-8, from a 20,000-zero witness), and 591 to 594 are red crosses excluded by a two-phase dual cover (largest q2 equal to 0.9326, below 1). Panel (b) is a bar chart showing the best margin at length 590 rising from -1.29e-6 at 2,000 zeros through -0.123e-6 at 5,000 and -0.010e-6 at 10,000 before crossing strictly above zero to +0.0754e-6 at 20,000 zeros.
-->

Figure 1 shows both halves of the pinch side by side. On the left, the bracket from 589 to 592 of [Per26] closes onto the single exact answer 590; on the right, the bar chart shows why smaller zero tables kept missing it until 20,000 zeros shrank the tail loss below the true positive margin.

# Is it really proved? {#sec.proved}

Positive by seven in a hundred million is only convincing if the arithmetic is exact. Both bounds are checked with whole numbers and fractions, not rounded decimals, so there is no rounding error to worry about, and the length-590 witness is also cross-checked independently in Arb ball arithmetic. The checks rest on published, rigorously computed tables of the zeros (by Platt and by Platt and Trudgian, and the LMFDB), which are cited as hypotheses. In particular, the 20,000 zeros used must be known to be simple and complete, which the paper derives from those tables alone; a sign check of the Hardy function on 20,001 short intervals is only a cross-check. A companion Lean 4 development checks the logical assembly of the main theorem over an abstract cosine symbol, taking the exact rational certificates, the Riemann hypothesis, and the zero-data bounds as named hypotheses, while the actual numerical proofs rest on the exact rational Python certificates and the independent Arb cross-check.

# What this does and does not show {#sec.scope}

It shows that, if the Riemann hypothesis holds, no run of one sign of the second differences is longer than 590. If in addition the unrelated-frequencies hypothesis holds, runs of exactly that length do occur. It does not prove the Riemann hypothesis, and it does not decide the unrelated-frequencies hypothesis. It also does not say where the long runs are.

# Use of AI {#sec.ai .unnumbered}

Claude (Anthropic) and Gemini (Google) were used in December 2026, under the author's direction, for drafting, figures and checks.

# Read the research paper {#sec.read .unnumbered}

*The longest sign run of Keiper-Li second differences is exactly 590*, Michaël Perreault. Preprint, version 1.2.0, 2026-12-19, Zenodo (concept DOI): [doi:10.5281/zenodo.24982612](https://doi.org/10.5281/zenodo.24982612); it continues the paper [[Per26]](https://doi.org/10.5281/zenodo.24517615).

# References {#sec.refs .unnumbered}

[Per26] M. Perreault, *The longest sign run of Keiper-Li second differences: a torus problem and its dual*, 2026, Zenodo (v1.3.2, concept DOI), https://doi.org/10.5281/zenodo.24517615.

# Version history {#sec.hist .unnumbered}

**Version 1.2.0 (19 December 2026).** Updated the cited bracket of [Per26] (version 1.3.2) from 589 to 593 to 589 to 592 across the text and Figure 1, and stated plainly the scope of the companion Lean 4 development versus the exact rational Python certificates and independent Arb cross-check. No mathematical claim of this paper changed.

**Version 1.1.0 (12 December 2026).** Aligned metadata and figures with version 1.1.0 of the paper.

**Version 1.0.0 (8 December 2026).** Initial public release.
