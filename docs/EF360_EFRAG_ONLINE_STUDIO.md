# ESG360 Online Studio — EFRAG integration

Status: DRAFT / NOT PRODUCTION

## Objective

Provide a branded ESG360 Academy workspace where a client can:

1. create a company reporting project;
2. enter VS/VSME disclosure data;
3. receive validation and completeness messages;
4. attach supporting evidence;
5. generate an Inline XBRL report, XBRL-JSON and report package;
6. download the generated outputs.

## Technical baseline

The conversion engine is the official open-source EFRAG Digital Template to XBRL Converter. It is a Python/Flask application and must run server-side. The public ESG360 website remains the presentation layer.

Planned topology:

- `esg360academy.pl`: existing public website;
- `studio.esg360academy.pl`: client workspace and API;
- EFRAG converter worker: private server-side process;
- persistent storage: private project files and generated reports;
- audit record: immutable conversion metadata, validation result and timestamps.

## Safety gates

- No production merge from this branch.
- No public upload endpoint until authentication, file limits, malware scanning and retention rules are configured.
- No direct call to EFRAG's public converter.
- No customer data is sent to external AI services.
- Reports are downloadable only after validation passes.
- Every conversion stores the converter version, taxonomy version and result hash.

## Hosting constraint

The current Premium web hosting cannot run the official Python/Flask converter. Deployment therefore remains blocked until a Python-capable backend environment is selected and approved.

## Required API contract

- `GET /api/health`
- `POST /api/projects`
- `GET /api/projects/:id`
- `POST /api/projects/:id/disclosures`
- `POST /api/projects/:id/evidence`
- `POST /api/projects/:id/convert`
- `GET /api/projects/:id/status`
- `GET /api/projects/:id/download/:format`

The API must reject conversion when required fields, evidence or validation checks are incomplete.

## Acceptance criteria

- Mobile and desktop form QA pass.
- A known EFRAG sample workbook converts successfully.
- Validation errors are visible and actionable.
- Generated Inline XBRL is viewable.
- XBRL-JSON and report package hashes are recorded.
- No secrets or customer files are committed to Git.
