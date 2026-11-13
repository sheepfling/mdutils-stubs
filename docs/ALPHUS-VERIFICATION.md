# Alphus verification

The common [development guide](../DEVELOPMENT.md) describes checker and target
environments, pinned Alphus v0.0.3, and the shared local/CI commands. Alphus is
a development dependency, not part of the distributed stubs' runtime dependencies.
The `dev-experimental` group remains a compatibility alias for the same pin.

The default `check` profile combines stubs, Python and Markdown checks.
The optional `stub-package` profile retains source-policy analysis separately.
Hosted CI preserves its merge-only/manual trigger and now uses the shared gates.
A normal pull-request update still does not start that workflow.

Package-owned API inventories, runtime assertions, packaging checks and reviewed
allowlists stay here. The earlier native fixture checker remains an explicit
parity lane during migration. Its configuration-validation tests are retained;
see the development guide for the diagnostic-path limitation shared by both runners.
