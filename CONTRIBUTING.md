# Contributing

This repository publishes the personal engineering portfolio of Oktafian Bayu Prakosa, S.T. Issue reports for broken links, accessibility regressions, WCAG/APCA contrast findings, or typo fixes are welcome.

## Local Validation

Before opening a pull request, run the built-in quality gates:

```bash
node --check scripts/simulators.js
python scripts/ci_gate.py
```

All HTML changes must preserve:
- Zero em dashes (`U+2014`) and zero en dashes (`U+2013`) in UI prose
- Explicit `width`, `height`, and `alt` attributes on every `<img>`
- Image byte sizes under `300 KB`
- Strict confidentiality boundaries (no PII or proprietary corporate data)
