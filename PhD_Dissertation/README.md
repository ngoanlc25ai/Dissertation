# Manuscript source (CVIU submission)

Main file: `manuscript.tex` (Elsevier CAS single-column class `cas-sc`).

Build:

```bash
latexmk -pdf manuscript.tex
```

`cas-sc.cls` and `cas-common.sty` (Elsevier CAS bundle, LaTeX Project Public License 1.3c) are included,
so no extra TeX package is needed. Figures are in `figures/`. The bibliography is inline (`thebibliography`).

`Review/` holds the reviewer reports and the responses. `_not_for_submission/` holds unused templates and old material.

Before submission, keep `\showauthorchecksfalse`: compilation then fails if any `\authorcheck{}` marker is left.
