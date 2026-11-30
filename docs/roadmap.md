# Roadmap (18 months, student pace ~15–20 h/week)

Dates are targets, not promises. Each phase ends with something tested and documented.

| Months | Phase | Main outcome |
|---|---|---|
| 1–2 | Foundation / CodeGuard | AST scanner, first rules (PY001–PY003), CLI, pytest, rule-based engine design |
| 3–4 | CodeGuard evaluation | Labeled sample set; precision / recall / false-positive measurements |
| 5–7 | SupplyGuard | Dependency parsing, SBOM, known-vulnerability lookup |
| 8–11 | NetGuard | Anomaly detection on authorized public network datasets |
| 12–15 | Aegis ML | ML ranking of findings, compared against the rule-based baseline |
| 16–18 | PrivacyGuard + write-up | Privacy-pattern detection; final research report with real results |

Tools are added only when needed: Python, pytest and Git now; Go, SQLite,
FastAPI and Docker later if a module requires them.

## Lesson log

- [ ] Lesson 001 — CodeGuard engine: PY001 eval, PY002 exec, CLI, 3 tests
- [ ] Lesson 002 — rule-based engine architecture
