# The longest sign run of Keiper-Li second differences is exactly 590

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24982612.svg)](https://doi.org/10.5281/zenodo.24982612)

Author: Michaël Perreault

Assuming the Riemann hypothesis (RH) and rigorously computed zero data, the longest window on which the torus sum of the zero formula for the second differences of the Li coefficients keeps one sign is exactly 590 (strict and closed versions agree). This closes the bracket from 589 to 592 of Perreault (2026, doi:10.5281/zenodo.24517615), "The longest sign run of Keiper-Li second differences: a torus problem and its dual". Length 591 is excluded by a hybrid one-phase and two-phase dual certificate, and length 590 is attained by an aligned witness built from 20,000 zeros. Each result carries its hypotheses and label in the paper. Version 1.2.0 corrects the cited upper bound from Perreault (2026, doi:10.5281/zenodo.24517615) from 593 to 592 and clarifies the scope of the Lean 4 development; see the Version history in the paper.

Status: version 1.2.0, 2026-12-19. Concept DOI: [10.5281/zenodo.24982612](https://doi.org/10.5281/zenodo.24982612). Paper PDF: [keiper-li-exact-run-length.pdf](keiper-li-exact-run-length.pdf) (source: [paper.md](paper.md)). Short introduction: [intro/how-long-can-a-sign-run-last.pdf](intro/how-long-can-a-sign-run-last.pdf) (source: [intro/intro.md](intro/intro.md)).

## Machine-checked Lean 4 verification

The folder [lean/](lean/README.md) holds a Lean 4 development (Lean v4.36.0, core library only, no Mathlib, no `sorry`, no `native_decide`, no new axiom). It checks only the logical assembly of the main theorem T1 over an abstract ordered field and an abstract cosine symbol `cs`: weak duality and the dual exclusion, the soundness of the arc cover of the first phase, the exclusion of length 591, the aligned-tail bound, the witness of length 590, and the final statement that a positive window of length L exists if and only if L <= 590.

Every numerical input, RH, and the zero-data bounds enter as named structure hypotheses (fields of `Cert591`, `CosFacts`, and `Witness`): the dual certificates on each arc, the arc cover, the evenness and monotonicity of `cs`, and the certified head margin of the witness. The actual numerical proofs rest on the exact rational Python certificates (`code/certify_2phase_L591.py`, `code/certify_c1_L590.py`) and the independent Arb cross-check (`code/arb_crosscheck_c1_L590.py`), not on Lean. Build and check with `lake build` and `lake env leanchecker` as in [lean/README.md](lean/README.md).

## Licences

- Text (`paper.md`, `intro/intro.md`, the PDFs): CC BY 4.0, see [LICENSE-paper.md](LICENSE-paper.md).
- Code in `code/`: MIT, see [LICENSE](LICENSE).

## Rebuild the PDF

Built from `paper.md` with mdtexpdf, a Markdown-to-LaTeX converter (pdfLaTeX). Rebuilding is optional; the certificates run on their own.

## Re-run the certificates

Python 3 and mpmath. Run from this folder; each command writes to `OUT`, never to the archived files.

```
mkdir -p OUT
python3 code/certify_2phase_L591.py data/z2000.json data/vectors_2phase_L591.json OUT/cert_2phase_L591.json
python3 code/certify_c1_L590.py data/z20001_lmfdb.txt data/witness_590_K20000.json OUT/cert_c1_L590.json
```

The second command takes a few minutes; add `--skip-hardy` to re-run only the exact sums.
