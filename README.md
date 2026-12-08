# The longest sign run of Keiper-Li second differences is exactly 590

Author: Michaël Perreault

Assuming the Riemann hypothesis (RH) and rigorously computed zero data, the longest window on which the torus sum of the zero formula for the second differences of the Li coefficients keeps one sign is exactly 590 (strict and closed versions agree). This closes the bracket from 589 to 593 left by the earlier paper "The longest sign run of Keiper-Li second differences: a torus problem and its dual" (DOI 10.5281/zenodo.24517615). Length 591 is excluded by a hybrid one-phase and two-phase dual certificate, and length 590 is attained by an aligned witness built from 20,000 zeros. Each result carries its hypotheses and label in the paper.

Status: version 1.0.1, 2026-12-08. Concept DOI: [10.5281/zenodo.24982612](https://doi.org/10.5281/zenodo.24982612). Paper PDF: [keiper-li-exact-run-length.pdf](keiper-li-exact-run-length.pdf) (source: [paper.md](paper.md)). Short introduction: [intro/how-long-can-a-sign-run-last.pdf](intro/how-long-can-a-sign-run-last.pdf) (source: [intro/intro.md](intro/intro.md)).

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
