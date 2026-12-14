# AGENTS.md — AdditiveOps

Context for future agent sessions working on this repo. Read this before making changes.

## What this is

A Frappe/ERPNext custom app (`additiveops`, module `Additive Ops`) implementing the PRD in
[additive-ops.md](additive-ops.md). Dockerized dev environment modeled on `../loupe24k`
(same Dockerfile/docker-compose/Makefile shape — check that repo for the proven pattern
before reinventing one here).

- Site: `additiveops.localhost:8080`, login `Administrator` / value of `ADMIN_PASSWORD` in `.env`.
- Stack: ERPNext/Frappe **v16.62.0** (pinned via `FRAPPE_BRANCH` build arg).
- `.env` is gitignored; `.env.example` is the checked-in template.

## Core design decision: reuse ERPNext, don't fork it

The data model went through a deliberate rework (see git history / past session) to cut
custom doctypes down to only what's genuinely new. **Before adding a new doctype, check
whether an ERPNext core doctype already models the concept** — extend it with Custom
Fields instead. Confirmed mappings already in place:

| Print-farm concept | Lives on |
|---|---|
| A printer | Core **Workstation** + custom fields (`additiveops_connection_url`, `additiveops_api_key`, `additiveops_build_volume_x/y/z`, `additiveops_is_under_maintenance`, `additiveops_supported_materials`) |
| A finishing step, planned vs. actual time | Core **Work Order / Job Card** + custom waiver fields (`additiveops_is_waived`, `additiveops_waiver_reason`, `additiveops_waived_by`) |
| A custom quote & price build-up | Core **Quotation** + custom fields (`additiveops_parameter_values`, `additiveops_price_components`, `additiveops_production_job`) |
| Printer live-state values | Core **Workstation.status** Select, extended via a **Property Setter** appending `Paused` — never fork a core Select field, extend its options instead |
| Field-change audit trail (who/when/why for a status change) | Frappe's built-in Version/timeline on any `track_changes: 1` doctype — don't build a custom "history" child table for a single-value field change |

Custom fields on core doctypes keep the `additiveops_` fieldname prefix intentionally
(namespacing against other apps' custom fields on the same core doctype) — that prefix
is **not** removed even though the doctype-name prefix was.

### The 9 doctypes that are genuinely new

No core ERPNext equivalent exists for these, so they're real doctypes under
`additive_ops/doctype/`, named **without** an `AdditiveOps` prefix (checked against all
875 core Frappe+ERPNext doctype names for collisions — none found, confirmed safe):

- `Production Job` — the hub; one record per demand-to-shipment thread. Links to core
  `Quotation`, `Workstation`, `Sales Order`, `Work Order`, `Delivery Note`, and to
  `Channel Order` below. Uses plain `status`/`status_reason` and
  `operational_status`/`operational_status_reason` fields (no custom log child tables —
  see Version/timeline note above) plus two genuine append-only child tables:
  `printer_assignments` (Job Printer Assignment) and `channel_sync_log` (Channel Sync Log).
- `Channel Order` — thin import/dedupe ledger for Etsy/Shopify/WooCommerce orders; keeps
  a `raw_payload` (JSON) field for audit instead of a structured Items child table (Sales
  Order Item already covers that once conversion succeeds).
- `Sales Channel`, `Quotation Parameter` (+ `Quotation Parameter Value`,
  `Quotation Price Component` child tables), `Job Printer Assignment`, `Channel Sync Log`,
  `Workstation Supported Material`.

No controller business logic yet (BR enforcement, state-transition rules, OctoPrint
polling, channel import/sync) — that's deliberately deferred to a later pass. Current
`.py` controllers are empty `class X(Document): pass` stubs.

### Roles

Five roles created idempotently via `additiveops/setup/install.py` (`create_roles()`,
called from both `after_install` and `after_migrate`): Print Farm Manager, Operator,
Quoting Coordinator, Post-Processing Staff, ERP Administrator. Permission rows on each
doctype reference these.

### Custom Fields pattern

Defined as a `CUSTOM_FIELDS` dict in `additiveops/setup/install.py`, applied via
`frappe.custom.doctype.custom_field.custom_field.create_custom_fields(..., ignore_validate=True)`
— the same pattern loupe24k uses. Wired through **both** `after_install` and
`after_migrate` hooks so it self-heals on every `bench migrate`, not just fresh installs.
When adding a new custom field, add it to this dict — don't create one-off fixture JSON.

## Known gotchas (hit and fixed once already — don't re-derive)

- **`docker cp` into an existing directory nests instead of merging.** If the target
  directory already exists inside the container, `docker cp src dst` creates
  `dst/src-basename/...` instead of overwriting `dst`'s contents. Always `rm -rf` the
  target first (may need `--user root` on the exec if files were previously written as
  root), then `docker cp` into the now-absent path.
- **Doctype controller class name must preserve exact casing.** Derive it as
  `name.replace(" ", "").replace("-", "")` — never `.capitalize()` per word, which
  lowercases "AdditiveOps" to "Additiveops" and causes
  `ImportError: <DocType Name>` when Frappe tries to load the controller.
- **Asset baking at Docker image-build time needs `sites/apps.txt` written manually.**
  `bench build`'s asset-linking step reads that file to know which apps to link; it's
  normally written by the compose `configurator` service at *container start*, which
  hasn't happened yet during `docker build`. Write it yourself in the Dockerfile before
  calling `bench build`.
- **Don't run a full `bench build` (no `--app` filter) at image-build time** — it tries to
  build the Studio frontend, which needs a real site config that doesn't exist yet, and
  fails. For a static-assets-only app (our case — just a logo, no JS/CSS), skip `bench
  build` entirely and hand-create the one symlink it would have made:
  `ln -s .../apps/additiveops/additiveops/public /home/frappe/frappe-bench/assets/additiveops`.
- **The base image's `entrypoint.sh` always replaces `sites/assets` at container start**
  with a symlink to `/home/frappe/frappe-bench/assets` (a separate path baked into the
  image layer, *not* the shared `sites` volume). Any asset change must land at that
  `frappe-bench/assets` path to survive a container restart — writing to `sites/assets`
  directly (e.g. via a runtime `bench build`) gets silently discarded on next start.
- **`app_logo_url` only covers in-app surfaces** (the app switcher once you're inside a
  module). Getting a tile on the Apps screen (`/apps`, `/desk`) needs a separate
  `add_to_apps_screen` hook entry in `hooks.py`.
- **`/etc/hosts` needs `additiveops.localhost` added manually** (requires sudo — no TTY
  in this environment for interactive password entry; `osascript -e 'do shell script
  "..." with administrator privileges'` works for a GUI password prompt as a fallback).

## Workflow reminders

- After any change under `apps/additiveops/`, the fastest dev loop is: `docker cp` the
  changed files into the running `additiveops-backend-1` container, clear any
  `__pycache__`, restart backend, `bench --site additiveops.localhost migrate`. Rebuild
  the Docker image (`docker build ...`) afterward so `make install`/`make nuke &&
  make install` stays reproducible from a clean state — don't leave the image stale
  relative to the host source tree.
- Before deleting/renaming a doctype, check whether any rows exist
  (`SELECT COUNT(*) FROM \`tab<Name>\`` via `bench mariadb`) — safe to do a straight
  source-level rename (delete old doctype files, create new, let orphan-cleanup in
  `bench migrate` drop the old DB table) only when empty, which has been true so far
  since this is pre-data. Don't assume that stays true forever.
