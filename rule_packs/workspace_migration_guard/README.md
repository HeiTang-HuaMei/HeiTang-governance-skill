# Workspace Migration Guard

Problem: work can be accidentally applied to the wrong project or migrated with hidden dependencies.

Scope: guard project boundaries, copied artifacts, dependency assumptions, and migration evidence.

Inputs: source declaration, target declaration, copied file manifest, dependency manifest.

Outputs: migration guard report.

Checks: no business-code copy, dependency isolation, sanitized examples, target path confirmation.

Failure modes: external project misattached, source runtime dependency leaked, unredacted case copied.

When to use: when deriving governance assets from another project.

When not to use: edits wholly inside one established repository.
