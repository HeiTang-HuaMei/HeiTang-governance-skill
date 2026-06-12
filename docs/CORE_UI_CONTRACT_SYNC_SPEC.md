# Core UI Contract Sync Spec

Core UI Contract Sync checks a generic display chain:

- `core_evidence.json`
- `ui_fixture.json`
- `ui_asset_manifest.json`
- `display_contract.json`

The fixture must point to the core evidence id, the asset manifest must point to the fixture id, and the display contract must include `source_trace`.

UI cannot claim runtime execution when the core contract is `static_display_only`.
