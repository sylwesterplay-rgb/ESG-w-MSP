# EFRAG VS 2.0.1 — intake and offline acceptance gate (2026-12-26)

Status: HOLD_REAL_CONVERSION / NOT PRODUCTION. Public sample only.

## Pinned upstream

Official EFRAG release: [version/2.0.1](https://github.com/EFRAG-EU/Digital-Template-to-XBRL-Converter/releases/tag/version/2.0.1), published 2026-12-01; commit `01d6c0ed05151a982a6a91641424c3feb4c681a1`.
License: MIT (upstream pyproject). Dependency installation and transitive license/security review are pending.

| Public asset | bytes | Git blob SHA-1 | SHA-256 |
| --- | ---: | --- | --- |
| VS-Digital-Template-2.0.1.xlsx | 769039 | 05552a965718a0660fcd009f77eacd30e042d507 | e1669a63baeb9219e7ec66e42382ac61c0ff903e8b61cdb212b812be5f896443 |
| VS-Digital-Template-Sample-2.0.1.xlsx | 775949 | 4858a23402b0373a79fe04b9bb0be7a0e08a9ed9 | 61c9bbe90b122ebf1dae091a968e14e9bce80bd6a51408e7354fa6f750c01f58 |

Verified local bytes against the Git blob identities and ZIP CRC. The blank official workbook contains 16 sheets and 844 defined names (global + local).

## Prior work and migration

The private RC03 adapter was read locally, not transferred into this public repo. It targeted 2.0.0, with 57 historical candidate rules and zero approvals. Comparing its recorded named ranges against the actual 2.0.1 workbook yielded 42 exact range checks, 2 mismatches, and 13 rules without candidates. These counts do not establish semantic equivalence, unit equivalence or applicability. All 57 remain HOLD.

The existing private checklist bridge R1 exports only explicitly selected self-assessment statuses. It must remain distinct from disclosures and must never approve evidence or enable reports. No private mapping, client data, commercial template or checklist data has been committed.

## Offline smoke run

Use an isolated Python 3.11+ test environment with the official clean pinned checkout and the package installed from it. Independently review and pin all necessary taxonomy packages, including dependencies, before testing. Their locations and hashes are not assumed. No public converter HTTP requests are made. Enforce network isolation externally as well as the upstream `--offline` option.

Run `python backend/efrag_smoke.py --checkout /path/to/clean-checkout --sample /path/to/VS-Digital-Template-Sample-2.0.1.xlsx --manifest /path/to/reviewed-manifest.json --packages /path/to/taxonomy` in the same Python environment as the installed converter. The manifest expects a release, review_status, and packages with name and SHA-256. Do not mark the manifest APPROVED before review. No manifest with invented package hashes is provided. Run under a process timeout.

This smoke tests the exact public sample; it does not accept customer workbooks and does not create persistent report downloads. It checks upstream structured conversion/validation results rather than trusting CLI exit status. It requires the package and XBRL-JSON validation stages to have run. It records a run ID and output hashes only on pass.

## QA evidence

- Local Python 3.12.16: 3/3 acceptance gate unit tests PASS (synthetic fixtures; no real EFRAG conversion).
- Actual public sample identity and ZIP integrity: PASS.
- Actual blank template identity and ZIP integrity: PASS.
- Prior mapping technical comparison: 42 / 2 / 13; approved 0/57.
- Python syntax of the updated application and API tests: PASS.
- Node syntax of updated Studio JS: PASS.
- Full Flask API tests: NOT RUN (Flask unavailable in local environment).
- Actual EFRAG/Arelle conversion: NOT RUN (dependencies and reviewed taxonomy package manifest unavailable).
- Production data entry and conversion remain disabled; no deployment or purchase.
