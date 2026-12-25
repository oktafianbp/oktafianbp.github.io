# Contributing

This repository hosts the static engineering portfolio of Oktafian Bayu Prakosa, S.T. Reports for broken links, accessibility issues, contrast regressions, or typos are welcome via GitHub Issues or pull requests.

## Local Validation

Before opening a pull request, run the built-in syntax and static checks:

```bash
node --check scripts/simulators.js
python scripts/ci_gate.py
```

All HTML changes must preserve:
- Semantic headings, landmarks, and keyboard accessibility
- Explicit `width`, `height`, and `alt` attributes on every `<img>`
- Image byte sizes under `300 KB`
- Strict confidentiality boundaries (no PII or proprietary corporate data)
