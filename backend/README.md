# ESG360 EFRAG backend scaffold

This directory defines the server boundary for the official EFRAG converter. It is not production-ready and is intentionally not connected to the public site.

## Requirements

- Python 3.11+
- the official EFRAG Digital Template to XBRL Converter source
- Arelle and its taxonomy packages
- private file storage
- authentication and CSRF protection
- malware scanning and strict upload limits

## Planned implementation

The backend will wrap the converter's Python pipeline rather than call the public EFRAG web converter. The public EFRAG converter explicitly instructs integrators to use the published source code for integrations.

Before enabling customer data, implement:

- authenticated project ownership;
- encrypted/private storage;
- upload validation for XLSX, DOCX and PDF;
- background conversion jobs with timeouts;
- validation-result persistence;
- signed, expiring download URLs;
- deletion and retention controls;
- audit log containing converter and taxonomy versions.

## Current status

The project API is disabled outside Flask test mode. The static Studio is a non-production interface; no customer submissions are accepted. See [the pinned EFRAG 2.0.1 intake and acceptance gate](../docs/EF360_EFRAG_201_QA.md) for the public-sample runner and outstanding checks. No report conversion or download endpoint is live.
