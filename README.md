# Aegis — Software Security Intelligence Platform

> **Status: early development (Month 1 of an 18-month learning roadmap).**
> Nothing here is production-ready. No benchmark results exist yet.

Aegis is a personal research and learning project by a student. It is being built
module by module to study how software security problems can be detected
automatically, and to measure honestly how well simple techniques work.

## Research question

> Does *contextual* static analysis detect insecure code patterns more accurately
> than *simple rule-based* matching?

The plan is to answer this with measured **precision**, **recall**, and
**false-positive rate** on labeled code samples. Until those measurements exist,
this README makes no claims about accuracy.

## Modules

| Module | Purpose | Status |
|---|---|---|
| **CodeGuard** | Static analysis of Python code using the `ast` module | In progress |
| SupplyGuard | Dependency and SBOM analysis | Planned |
| NetGuard | Network anomaly detection on authorized public datasets | Planned |
| Aegis ML | ML-based ranking of findings | Planned |
| PrivacyGuard | Detection of privacy-sensitive data handling | Planned |

Modules are built sequentially. See [docs/roadmap.md](docs/roadmap.md).

## CodeGuard (planned first rules)

| Rule | Pattern |
|---|---|
| PY001 | Use of `eval()` |
| PY002 | Use of `exec()` |
| PY003 | Use of `pickle.loads()` |

## Getting started

Requires Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## Ethics

Aegis is used only on code and systems I own, and on datasets that are publicly
released for research. See [docs/ethics.md](docs/ethics.md).

## License

MIT — see [LICENSE](LICENSE).
