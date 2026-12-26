# EFRAG 2.0.1 — RC04 candidate migration

2026-12-26 | HOLD_NO_EXPORT | NOT PRODUCTION

The private RC03 mapping was migrated in an isolated workspace against the pinned official blank workbook and sample recorded in [the intake report](EF360_EFRAG_201_QA.md). Both original SHA-256 values were checked before the migration and again after the read-only inspection; no workbook was saved or modified.

| Technical result | Rules |
|---|---:|
| Unchanged exact named range | 42 |
| Moved exact named range | 2 |
| Helper input candidate (label, unlocked cell, populated example) | 12 |
| Incompatible measurement, explicitly blocked | 1 |
| Authorized exports | 0 |

All 57 rules remain HOLD. Named-range identity is not proof of semantic equivalence. Helpers do not represent independent XBRL facts. Changed definitions, multi-cell inputs, duplicate source field IDs and conditions require separate review. Extended Excel validation is not fully supported by the read-only inspection library; no official workbook was modified.

Local migration QA: 6/6 PASS, including negative tests for a tampered template and ambiguous range, plus explicit no-export checks. The private reviewed-candidate package (map, code, tests, QA) has been saved in the user's private Library; not replicated in this public repository. Package SHA-256: `742af18d1540e0117d8a4ac57c652d0686ac5d659d95ab9f8d2222906921f073`.

Real EFRAG/Arelle conversion remains HOLD; converter and dependencies are not installed. An attempted read-only Git ref lookup encountered a TLS certificate verification error. Verification was not disabled. No new hosting or deployment has been requested.

Next gates: semantic/unit and applicability review; approved taxonomy package pinning; official public-sample offline conversion; Excel 365 parity and validation; authenticated project ownership and access control.
