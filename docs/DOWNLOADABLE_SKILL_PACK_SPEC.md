# Downloadable Skill Pack Spec

v0.5 packages HeiTang Codex Governance Skills as a local downloadable executable skill alpha.

Required artifacts:

- wheel
- source tarball
- zip bundle
- `SHA256SUMS.txt`
- release artifact manifest JSON and Markdown

The zip must exclude `.git`, caches, egg-info, temporary directories, runtime logs, local cache, and Project_01 files.

This is not stable, release ready, production ready, GitHub ready, or PyPI ready.

v0.6 advances the pack stage to `local_rc_hardening_alpha` while preserving all non-release and offline constraints.

v0.7 advances the stage to `cli_first_multi_adapter_governance_pack_alpha`. The CLI remains the sole execution entrypoint; adapter exports contain only rules, checklists, usage notes, and offline smoke scripts.
