# Product Requirements Document — AdditiveOps

This document describes **what** AdditiveOps must accomplish and **why**. It is technology-independent. How users interact is in [docs/ux/additive-ops.md](../../ux/additive-ops.md). How it is built is in [docs/technical/additive-ops.md](../../technical/additive-ops.md). When and who is in [docs/project/additive-ops.md](../../project/additive-ops.md). Domain terms are in [docs/product/glossary.md](../glossary.md).

Delivery history after this rewrite lives in [CHANGELOG.md](../../../CHANGELOG.md), not in this file.

---

## 1. Document Information

| Field | Value |
|---|---|
| Product / feature name | AdditiveOps |
| Version | 1.0 |
| Status | Draft |
| Author | Fafadia Tech |
| Last updated | 2026-09-01 |
| Related PRDs | None |

---

## 2. Product Summary

AdditiveOps is a **3D print farm operations layer** for organizations that already run ERPNext. It unifies live printer fleet management, multi-channel order intake from Etsy, Shopify, and WordPress WooCommerce, configurable custom quotations, production job scheduling and assignment, post-processing time capture, and fulfillment handoff — without replacing the customer’s financials, stock, manufacturing, selling, or CRM books.

The organizing idea is one **production job** as the thread from **channel or custom demand** through **quote → print → post-process → ship**, with the **printer fleet** as live capacity and ERPNext as the system of record for money, stock, and delivery.

AdditiveOps is an additive customization package: it extends existing sales orders, work orders, delivery notes, and party records rather than inventing a parallel order or shipment book.

---

## 3. Problem Statement

Operators running a multi-printer farm face constraints that generic ERP and marketplace dashboards do not model together:

- Orders arrive from Etsy, Shopify, WooCommerce, email, and direct messages with no single production queue.
- Printer status lives in slicer apps, vendor clouds, or walk-arounds — there is no farm-wide picture of capacity, errors, or bottlenecks.
- Custom-job quotes are built in spreadsheets with inconsistent formulas; post-processing labor and finishing time are easy to forget.
- Post-processing is invisible until shipping slips, so promised lead times are unreliable and true job cost is unclear.
- Fulfillment status must be updated manually in each sales channel after the package leaves the bench.

Today many print farms stitch together marketplace admin panels, printer software, and side spreadsheets. Those sources do not reconcile and leave a weak audit trail from order to shipped parcel. AdditiveOps exists to give one auditable pipeline from demand to delivery while keeping ERPNext as the official book.

---

## 4. Objectives

- Channel and custom orders enter one production pipeline without duplicate unofficial tracking.
- Authorized users see **live printer state and print progress** across the registered fleet.
- Custom quotations use **admin-defined parameters** with consistent, visible price build-up.
- Post-processing **planned vs actual time** is captured per job and step for costing and capacity planning.
- Production jobs progress through defined states to **ready to ship**, with fulfillment status reflected on connected channels once ERP-confirmed shipment exists (see OQ-002).
- Printer assignment respects declared machine capabilities so incompatible jobs are not queued blindly.
- Historical quotations retain the parameter values and pricing logic in effect when they were saved.
- Custom quotations reflect a defined cost model — material, electricity or machine time, print-preparation labor, post-processing labor, and markup — with taxes applied through ERPNext on order conversion.
- Operators can update operational job status on the shop floor within policy-defined transitions.

---

## 5. Scope

### In Scope

- Printer registry: identity, location, supported materials, build volume, and connection health.
- **Live connectivity** to supported printer ecosystems for status, progress, paused/error/offline visibility, and print completion signals. **OctoPrint-compatible** connections are Must Have at launch; additional ecosystems are Future Scope (OQ-011).
- Fleet dashboard: idle, printing, paused, error, maintenance, and offline; utilization and jobs awaiting assignment.
- Assign, queue, and reassign production jobs to printers.
- Import orders from **Etsy, Shopify, and WordPress WooCommerce** into linked production jobs.
- Custom-order path: quotation built from configurable parameters (material, electricity or machine rate, print-preparation labor, post-processing labor, markup, finishing) → customer acceptance → sales order → production job; taxes on conversion follow ERPNext selling rules (BR-012).
- Post-processing: define step templates and per-job steps; record **planned and actual time** per step; gate readiness to ship on required steps (with formal waiver — BR-007).
- End-to-end production job states from quoted or imported demand through printing, post-processing, ready to ship, and shipped.
- Operator updates to production job operational status within policy-defined transitions, with audit trail (FR-030).
- Fulfillment alignment with existing ERPNext delivery and shipment records — not a parallel ship book.
- Status sync **back** to connected channels when shipment is ERP-confirmed (minimum scope: OQ-002).
- Reference attachments for print files (for example STL) as business information on quotes and jobs — not slicing or G-code generation.

### Out of Scope

- Replacing ERPNext financials, CRM, HR, or core stock and manufacturing semantics.
- Slicing, G-code generation, CAD hosting, or print-file repair as a product capability.
- Automated instant quote from an uploaded model without human review.
- Slicer integration or slicer-derived weight and material import into quotations (Future Scope).
- Marketplace listing creation, SEO, catalog management, or inventory publishing inside connected sales channels.
- A standalone manager portal or website outside the customer’s ERP desk in this release.
- Additional marketplaces beyond Etsy, Shopify, and WooCommerce in this release (Zoho, Odoo storefront, Amazon, PrestaShop — Future Scope; OQ-012).
- Printer repair logs, structured maintenance event history, preventive maintenance schedules, uptime percentage, and OEE metrics (Future Scope).
- Home Assistant and computer-vision-based print failure detection (Future Scope).
- Automatic material consumption from slicer or printer telemetry posting to ERP stock (Future Scope; OQ-005 closed).
- Continuous live GPS or shop-floor location tracking.

### Future Scope

- Slicer integration and slicer-informed quotation inputs (weight, material usage) with human confirmation.
- Structured printer **repair** log and **maintenance event** history beyond the maintenance flag.
- Preventive **maintenance schedule** per printer.
- **Uptime** percentage and **OEE** (availability, performance, quality) metrics per printer and fleet.
- **Home Assistant** integration for shop-floor environmental or device signals.
- Additional sales channels: Zoho Commerce, Odoo storefront, Amazon, PrestaShop, and other marketplaces (OQ-012).
- Additional printer connection types beyond OctoPrint-compatible (Bambu, Prusa, Klipper, vendor cloud — OQ-011).
- Automated or near-instant quoting from model metadata with human confirmation.
- Computer-vision-based print failure detection with operator alert and human confirmation.
- Filament and material consumption recorded automatically from slicer or printer telemetry posting to ERP stock.
- Predictive scheduling and capacity forecasting from historical print and post-processing times.
- Native mobile for shop-floor operators and post-processing technicians (see OQ-007).
- In-product push or email alerts beyond list visibility (see OQ-008).
- Customer-facing order-status portal.

### Requirements alignment (stakeholder review 2026-09-01)

Decisions from comparing stakeholder requirements against this PRD. **MVP** ships in v1.0; **Later** is a follow-on release; **Future** is explicitly out of v1.0.

| Stakeholder requirement | MVP | Later | Future |
|---|---|---|---|
| Slicer support | — | — | Yes |
| Quotes from slicer weight / auto material | — | — | Yes (with human confirmation) |
| Quotes: material, electricity, labor (prep + post), markup | Yes (manual parameters, FR-028) | — | — |
| Quotes: taxes | Yes (ERPNext on conversion, BR-012) | — | — |
| Repairs per printer | — | — | Yes |
| Maintenance log | Flag blocks assignments (FR-006) | Structured event log | Preventive schedule |
| Uptime and OEE metrics | Basic utilization (FR-029) | — | Formal uptime % and OEE |
| OctoPrint integration | Yes (FR-027) | — | — |
| Home Assistant | — | — | Yes |
| Ecommerce: Etsy, Shopify, WooCommerce | Yes | — | — |
| Ecommerce: Zoho, Odoo, Amazon, PrestaShop | — | — | Yes (OQ-012) |
| AI / computer-vision failure detection | — | — | Yes (OQ-013) |
| Fleet dashboard: utilization, state breakup, status | Yes (FR-003, FR-029) | — | — |
| Operator updates job status | Yes (FR-030) | — | — |

---

## 6. Target Users & Personas

- **Print farm owner** — Runs multiple printers and sales channels; needs utilization, backlog, and margin visibility without chasing spreadsheets.
- **Production manager** — Assigns jobs, balances the fleet, and clears errors and post-processing bottlenecks.
- **Machine operator** — Monitors assigned printers, acknowledges errors, confirms print start and completion when live telemetry is unavailable, and updates operational job status within policy.
- **Post-processing technician** — Performs finishing work (support removal, sanding, painting, assembly, packaging prep) and records actual time per step.
- **Quoting / sales coordinator** — Builds custom quotations from configured parameters and converts accepted quotes to orders.
- **ERP administrator** — Installs AdditiveOps, connects channels and printers, maintains quotation parameters and post-processing templates, and assigns roles.

---

## 7. User Roles

| Role | Responsibilities |
|---|---|
| Print farm manager | Register printers and connections; connect sales channels; view fleet and pipeline; assign and reassign production jobs; review utilization and backlog; authorize maintenance and waivers where policy allows. |
| Operator | View assigned printers and jobs; acknowledge printer errors; confirm manual print milestones when connection is down; update operational job status within policy (FR-030); cannot change quotation parameter definitions. |
| Quoting coordinator | Create and revise quotations using configured parameters; convert accepted quotations to sales orders and production jobs; attach reference files to quotes. |
| Post-processing staff | Record actual time against assigned post-processing steps; mark steps complete; cannot skip required steps without a recorded waiver. |
| ERP administrator | Install and configure AdditiveOps; define quotation parameters and post-processing step templates; manage channel and printer connections; assign AdditiveOps roles. |

A person may hold more than one role. Access remains scoped by the customer’s existing company and ERP permissions.

---

## 8. User Journeys

1. **Connect the fleet** — An administrator registers a printer, declares its capabilities, and establishes live connectivity. The printer appears on the fleet view with current status.
2. **Import a channel order** — A manager connects Etsy, Shopify, or WooCommerce and imports a new paid order. The product creates a linked production job without duplicate import if the same channel order is seen again.
3. **Quote a custom job** — A quoting coordinator receives an inquiry, builds a quotation from admin-defined parameters (material type and weight or cost, estimated print time, electricity or machine rate, print-preparation labor, post-processing labor, markup, finishing), shares the price build-up, and converts an accepted quote to a sales order and production job; taxes apply on conversion per ERPNext rules (BR-012).
4. **Assign and print** — A manager assigns the job to a capable printer. Live progress updates the job while printing; errors and offline states are visible on the fleet view and the job record.
5. **Post-process** — When printing completes, required post-processing steps open on the job. A technician records actual time per step until all required steps are done or formally waived.
6. **Ship and sync** — When the job is ready to ship, fulfillment follows the existing ERP delivery flow. Once shipment is ERP-confirmed, fulfillment status syncs back to the originating channel where connected.
7. **Review operations** — A manager reviews fleet utilization and state breakup (printing, idle, error, maintenance, offline), jobs awaiting assignment, post-processing backlog, and channel order queue without a side spreadsheet.
8. **Update job status on the floor** — An operator updates an assigned job’s operational status (for example awaiting materials, on hold, reprint needed) with a recorded reason when live telemetry or manager action is not immediately available.
9. **Evolve quoting** — An administrator adds a new quotation parameter (for example support-removal minutes). Saved quotations keep the parameter snapshot from when they were saved; new quotes use the updated definition.

Detailed interaction is in [docs/ux/additive-ops.md](../../ux/additive-ops.md).

---

## 9. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | Authorized users can register printers with identity, location, supported materials, build volume, and maintenance status. | Must Have |
| FR-002 | Authorized users can connect a registered printer for **live** status and print-progress monitoring when the printer’s ecosystem is supported; **OctoPrint-compatible** connections are Must Have at launch (FR-027). | Must Have |
| FR-003 | Authorized users can view a fleet dashboard showing each printer’s state: idle, printing, paused, error, maintenance, or offline, with last-known connection health. | Must Have |
| FR-004 | Authorized users can assign a production job to a printer and queue or reorder jobs on that printer subject to capability rules (BR-004). | Must Have |
| FR-005 | When a printer enters error or goes offline during an active job, the job and fleet views show the exception; reassignment is allowed with the prior assignment retained in history. | Must Have |
| FR-006 | A printer in maintenance cannot receive new job assignments until maintenance is cleared or overridden with a recorded reason. | Must Have |
| FR-007 | Authorized users can connect Etsy, Shopify, and WordPress WooCommerce as sales channels with credentials or authorization held per company policy. | Must Have |
| FR-008 | The product can import new paid orders from connected channels into linked production jobs, capturing channel identity, order reference, line items, customer shipping information, and order date. | Must Have |
| FR-009 | The same channel order cannot be imported twice; a repeat signal must match the existing production job (BR-002). | Must Have |
| FR-010 | Authorized users can map channel line items to production jobs according to the rule confirmed in OQ-003 (one job per order, per line, or explicit split). | Must Have |
| FR-011 | When a delivery is ERP-confirmed for a channel-originated job, fulfillment status syncs back to that channel per OQ-002 (minimum: shipped/fulfilled). | Must Have |
| FR-012 | ERP administrators can define quotation parameters: name, description, input type, unit, required or optional flag, default value, and whether the parameter affects price. | Must Have |
| FR-013 | Quoting coordinators can build quotations using the active parameter set, with a visible price build-up from parameter values and configured rates. | Must Have |
| FR-014 | When a quotation is saved or submitted, the product retains a snapshot of parameter definitions and values used on that quotation (BR-005). | Must Have |
| FR-015 | Authorized users can convert an accepted quotation to a sales order and linked production job without re-entering parameter values. | Must Have |
| FR-016 | Reference print files (for example STL) can be attached to quotations and production jobs as business information; the product does not slice or generate toolpaths. | Should Have |
| FR-017 | ERP administrators can define post-processing step templates (name, default planned time, required or optional). | Must Have |
| FR-018 | Production jobs carry the applicable post-processing steps, with planned time per step editable before work starts. | Must Have |
| FR-019 | Post-processing staff can record actual time and completion for each step on a job; time must be tied to a defined step (BR-006). | Must Have |
| FR-020 | Authorized users can compare planned vs actual post-processing time per job and per step. | Must Have |
| FR-021 | A production job follows a defined state progression from intake through printing, post-processing, ready to ship, and shipped; state history is retained. | Must Have |
| FR-022 | A job cannot move to Ready to Ship until required post-processing steps are complete or formally waived (BR-007). | Must Have |
| FR-023 | The production job record shows a single timeline: source (channel or quote), printer assignment, live print progress where connected, post-processing steps, and shipment. | Must Have |
| FR-024 | Production jobs link to existing ERPNext sales orders, work orders, and delivery notes where the customer uses those records — without replacing their standard meaning. | Must Have |
| FR-025 | Authorized users can manually override print state on a job when live connectivity is unavailable, with mandatory reason and audit trail (BR-003). | Should Have |
| FR-026 | Authorized users can install and configure AdditiveOps on a customer ERPNext instance without requiring other Fafadia Tech vertical packages. | Must Have |
| FR-027 | **OctoPrint-compatible** printer connections are supported as a Must Have live-connection type at product launch. | Must Have |
| FR-028 | Company setup provides a default quotation parameter catalog including material type and weight or cost, estimated print time, electricity or machine-hour rate, print-preparation labor, post-processing labor estimate, markup, and finishing; administrators can edit, add, or deactivate parameters. | Must Have |
| FR-029 | Authorized users can view fleet utilization with breakdown by printer state (printing, idle, paused, error, maintenance, offline) and count of production jobs awaiting assignment. | Must Have |
| FR-030 | Operators can update operational status on assigned production jobs within policy-defined transitions (for example awaiting, on hold, reprint needed), with mandatory reason and audit trail. | Must Have |
| FR-031 | When an accepted quotation converts to a sales order, tax treatment follows existing ERPNext selling and tax rules; the quotation price build-up may show a pre-tax subtotal (BR-012). | Must Have |

---

## 10. Business Rules

| ID | Rule |
|---|---|
| BR-001 | ERPNext is the system of record for money, stock, selling, manufacturing, and delivery. AdditiveOps must not maintain a parallel unofficial order, production, or shipment book. |
| BR-002 | Each imported channel order links to exactly one production job unless OQ-003 defines an explicit split or merge rule; duplicate import of the same channel order is refused. |
| BR-003 | When live printer connectivity is healthy, printer-reported status is authoritative for in-progress print state; manual override requires a recorded reason and is auditable. |
| BR-004 | A production job may be assigned only to a printer whose declared capabilities include the job’s required material and fit within build volume. |
| BR-005 | Saved quotations retain the parameter definitions and values in effect at save time; later administrator changes to the parameter catalog do not alter historical quotations. |
| BR-006 | Post-processing actual time must be recorded against a defined step on the job, not as an unstructured note alone. |
| BR-007 | A job cannot move to Ready to Ship until every required post-processing step is complete or formally waived by an authorized role with a recorded reason. |
| BR-008 | Channel fulfillment sync reflects ERP-confirmed shipment or delivery, not operator-only local status on the production job. |
| BR-009 | Deleting or deactivating a quotation parameter must not remove or corrupt parameter values shown on historical quotations. |
| BR-010 | A printer in maintenance cannot receive new assignments unless an authorized override is recorded. |
| BR-011 | Reference print files on quotes and jobs are attachments for human reference; the product does not treat them as executable print programs. |
| BR-012 | Taxes on converted sales orders follow ERPNext selling and tax configuration; AdditiveOps quotation build-up shows cost components and may show pre-tax subtotal but does not replace the ERP tax engine. |
| BR-013 | Operator job-status updates are limited to policy-defined operational transitions; they do not bypass post-processing completion, Ready to Ship gates, or ERP-confirmed shipment rules. |

---

## 11. Data & Information Requirements

The product must capture and retain, as business information (not a schema):

- Printer identity, location, capabilities (materials, build volume), connection status, and maintenance flag.
- Live print progress and last error or offline event per connected printer.
- Production job identity, current state, state history, and links to sales order, work order, and delivery where used.
- Channel source (Etsy, Shopify, WooCommerce), channel order reference, line items, and customer ship-to from import.
- Quotation parameter catalog and per-quotation snapshot of definitions and values, including material, electricity or machine rate, print-preparation labor, post-processing labor estimate, markup, and finishing.
- Quotation price build-up lines derived from parameters and rates; pre-tax subtotal where shown.
- Reference file attachments on quotations and jobs (identity and version reference only).
- Post-processing step templates and per-job steps with planned and actual time.
- Post-processing waiver: who waived, which step, reason, and when.
- Printer assignment history: printer, job, assign time, unassign reason if applicable.
- Manual print-state override: prior state, new state, reason, actor, time.
- Operator operational status update: prior status, new status, reason, actor, time.
- Channel fulfillment sync outcome: channel, job, shipment reference, sync time, success or failure reason.

---

## 12. Product Workflows

**Channel order.** Connect channel → import paid order → production job created → assign printer → live print → post-processing → ready to ship → ERP delivery confirmed → fulfillment sync to channel.

**Custom quote.** Inquiry → quotation from parameters → customer acceptance → sales order → production job → same print → post-process → ship path as above.

**Fleet.** Register printer → connect live → appear on dashboard → receive assignments → report progress → complete or error → release printer for next job or maintenance.

**Post-processing.** Print completes → steps instantiated from templates → technician logs actual time per step → manager reviews planned vs actual → job advances to Ready to Ship when BR-007 is satisfied.

**Maintenance.** Manager flags printer maintenance → new assignments blocked → existing job handled per reassignment rules → maintenance cleared → printer available again.

---

## 13. Web & Mobile Product Requirements

### Shared

- All in-scope capabilities are usable from the customer’s existing ERP desk for managers, coordinators, and administrators.

### Web-specific (only if behavior differs)

- Primary surface is the ERP desk in a browser. No separate AdditiveOps manager website in this release.

### Mobile-specific (only if behavior differs)

- Native mobile for operators and post-processing staff is not in this PRD’s MVP unless OQ-007 is closed as in-scope. Shop-floor capture is assumed at a desk or shared station until then.

---

## 14. Notifications & Communication

For this PRD:

- Users must be able to see printer errors, offline printers, jobs stuck in post-processing, and failed channel imports on the fleet view, job record, and operational lists (visibility in MVP).
- Channel fulfillment sync failures must be visible on the job with enough detail to retry or correct.
- Automated push, email, or chat alerts are Future Scope unless OQ-008 is closed as in-scope.

---

## 15. Reporting & Information Visibility

- Fleet utilization: printers by state (printing, idle, paused, error, maintenance, offline), time printing vs idle, error count in a period, and jobs awaiting assignment.
- Production pipeline: jobs by state, age in each state, and backlog by channel.
- Post-processing: planned vs actual hours by step template, job, and period.
- Channel intake: imported orders awaiting assignment; sync failures.
- Quotation: open quotes, conversion to order, parameter breakdown on accepted quotes.
- Single-job timeline from source through shipment on the production job record.

Dedicated executive dashboards beyond these inquiries are Future Scope unless a later UX spec adds them.

---

## 16. Search & Discovery Requirements

Users must be able to find:

- Printers by name, location, state, and material capability.
- Production jobs by state, channel, customer, printer, and date range.
- Channel orders by marketplace reference and import status.
- Quotations by customer, date, and acceptance status.
- Post-processing steps open or overdue on a job.
- Delivery and sync status for channel-originated jobs.

---

## 17. Permissions & Access Requirements

- Only ERP administrators define quotation parameters, post-processing templates, and channel or printer connections.
- Print farm managers assign printers, reassign jobs, flag maintenance, and authorize post-processing waivers where company policy allows.
- Operators update assigned jobs, acknowledge errors, and change operational job status within policy (FR-030, BR-013); they cannot edit quotation parameter definitions or channel credentials.
- Quoting coordinators create and revise quotations and convert accepted quotes; they cannot assign printers unless also granted manager capabilities.
- Post-processing staff record time and complete steps on assigned jobs; they cannot waive required steps unless explicitly granted.
- Access remains scoped by the customer’s existing company and ERP permissions.
- Marketplace customers and end buyers do not require AdditiveOps login in this release.

---

## 18. Exception & Edge Cases

- Printer goes offline mid-print: job shows offline/error; manager may reassign after recording reason; live state resumes when connection returns.
- Duplicate channel webhook or poll: second import refused; existing job linked (BR-002).
- Multi-line marketplace order: split or single job per OQ-003; partial shipment rules per OQ-010 if applicable.
- Quotation parameter deleted after historical quotes: historical values remain on saved quotations (BR-009).
- Live connectivity unavailable at assignment: job may proceed with manual milestones (FR-025, BR-003).
- Post-processing step skipped without waiver: job cannot reach Ready to Ship (BR-007).
- Channel sync fails after ERP shipment: failure visible; retry allowed; local job still shows shipped when ERP delivery is confirmed (BR-008).
- Job assigned to incapable printer: assignment refused (BR-004).
- Re-running setup against an already populated company must not duplicate printers, channel links, or parameter catalogs.

---

## 19. Non-Functional Product Requirements

- **Single system of record.** Orders, production, and shipment reconcile with ERPNext; there is no unofficial second order book.
- **Additive, not a fork.** AdditiveOps extends existing selling, manufacturing, stock, and delivery flows rather than replacing them.
- **Live fleet integrity.** When connected, printer-reported progress drives in-progress print state unless a documented manual override applies.
- **Auditability.** Assignments, state changes, parameter snapshots, post-processing time, waivers, and channel sync attempts are traceable on the production job.
- **Repeatable setup.** Installing or refreshing AdditiveOps company setup must be safe to repeat without corrupting live printers, jobs, or historical quotations.
- **Completeness.** Channel import, print assignment, post-processing time, and shipment sync are required outcomes of the in-scope pipeline, not optional footnotes.

---

## 20. Success Metrics

- Channel orders can be imported and assigned to a printer without a side spreadsheet tracking production.
- Fleet view shows live status for all connected printers during operating hours.
- Custom quotations show a complete parameter-based price build-up and convert to a production job without re-keying.
- Post-processing actual time is recorded on completed jobs for a defined set of steps.
- Shipped channel orders reflect ERP-confirmed fulfillment on the connected marketplace where sync is enabled.
- Production managers can state how many jobs are in each pipeline state and which printers are in error or maintenance without walking the floor.

---

## 21. Acceptance Criteria

- Given a supported printer is connected, when an authorized user opens the fleet view, then that printer’s current state and print progress (if printing) are shown.
- Given a paid Etsy order arrives on a connected channel, when import runs, then a production job is created with channel reference and line items and a second import of the same order is refused.
- Given an administrator defines quotation parameters including material cost, electricity rate, print-preparation labor, and post-processing labor, when a coordinator builds a quotation, then the price build-up reflects those parameters and a snapshot is retained on save.
- Given an accepted quotation, when the coordinator converts it, then a sales order and linked production job exist with the same parameter values.
- Given a job requires PLA and fits a 220×220×250 mm volume, when a manager assigns it to a printer that does not support PLA, then assignment is refused.
- Given required post-processing steps are incomplete, when a user tries to mark the job Ready to Ship, then the action is refused until steps are complete or formally waived.
- Given post-processing staff complete a step, when they record actual time, then planned vs actual is visible on the job and tied to that step.
- Given ERP delivery is confirmed for a Shopify-originated job, when fulfillment sync runs, then the channel shows fulfilled or shipped per OQ-002.
- Given a printer is flagged maintenance, when a manager tries to assign a new job to it, then assignment is refused until maintenance is cleared or overridden.
- Given an OctoPrint-compatible printer is registered, when an administrator connects it with valid credentials, then live status and print progress appear on the fleet dashboard.
- Given an operator is assigned a production job, when they update operational status to on hold with a recorded reason, then the job timeline shows the change and BR-013 gates are respected.
- Given an accepted quotation converts to a sales order, when ERPNext tax rules apply, then tax lines on the sales order follow existing ERP selling configuration (BR-012).

---

## 22. MVP Definition

| Priority | Items |
|---|---|
| Must Have | FR-001–FR-015, FR-017–FR-031, FR-026–FR-030; BR-001–BR-013; OctoPrint-compatible live connectivity; Etsy, Shopify, WooCommerce import; default quotation parameter catalog (FR-028); post-processing time; full production job pipeline; operator job-status updates; ERP-aligned fulfillment sync |
| Should Have | FR-016 reference file attachments; FR-025 manual print override with audit; maintenance blocking (FR-006); sync failure visibility and retry |
| Could Have | Dedicated executive dashboards; partial-shipment channel rules once OQ-010 is closed |
| Future Scope | Slicer integration and slicer-informed quoting; repair and maintenance event logs; preventive maintenance schedule; uptime % and OEE; Home Assistant; computer-vision failure detection; Zoho, Odoo, Amazon, PrestaShop channels (OQ-012); additional printer ecosystems (OQ-011); automated material consumption from telemetry; automated quoting from model metadata; predictive scheduling; native mobile (OQ-007); push/email alerts (OQ-008); customer status portal |

---

## 23. Project Requirements

Delivery phasing, owners, and dates: [docs/project/additive-ops.md](../../project/additive-ops.md) and [docs/project/roadmap.md](../../project/roadmap.md).

- Treat existing customers’ financials, stock, manufacturing, selling, and CRM as untouchable books of record.
- Live fleet connectivity and the full order-to-ship pipeline are MVP product rules, not optional project configuration.
- Channel and printer connection types supported at launch are OctoPrint-compatible for printers (FR-027) and Etsy, Shopify, WooCommerce for channels; additional types are Future Scope (OQ-011, OQ-012).

---

## 24. Risks & Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Users keep marketplace admin and spreadsheets beside the product | Pipeline drifts; sync conflicts | Make import and job assignment the path that updates production state; refuse duplicate channel import |
| Printer ecosystems fragment support | Some printers stay manual-only | OctoPrint Must Have at launch (FR-027); FR-025 manual path with audit; additional adapters per OQ-011 |
| Post-processing skipped informally | Wrong lead times and costing | BR-007 gate on Ready to Ship; time tied to defined steps |
| Channel API or policy changes | Import or sync breaks | Visible sync failures; retry; document supported channel capabilities in technical design |
| Quotes change when parameter catalog changes | Customer disputes | BR-005 snapshot on save |
| Live connectivity unreliable on shop network | Stale fleet view | Show connection health; manual override with reason; offline state on dashboard |

---

## 25. Assumptions

- Assumption: The customer already runs (or will run) ERPNext as the system of record for financials, stock, manufacturing, selling, and parties; AdditiveOps is the print-farm layer on that system.
- Assumption: The customer sells physical 3D-printed goods through at least one of Etsy, Shopify, WooCommerce, or direct custom quotation.
- Assumption: Printers targeted for live connectivity are reachable on the customer’s network from the ERP environment during operating hours.
- Assumption: End customers and marketplace buyers are parties or external contacts, not AdditiveOps product users.
- Assumption: At least some fleet printers are reachable via OctoPrint-compatible endpoints on the customer’s network.
- TBD: Production job granularity for multi-line channel orders (OQ-003).

---

## 26. Open Questions

| ID | Question | Owner | Status |
|---|---|---|---|
| OQ-001 | Which printer ecosystems or connection types are Must Have in MVP? | Product | **Closed** — OctoPrint-compatible is Must Have (FR-027); others Future Scope (OQ-011). |
| OQ-002 | What is the minimum channel sync-back in MVP: shipped/fulfilled only, in-production updates, tracking number, or all of the above? | Product | Open |
| OQ-003 | Is there one production job per channel order, one per line item, or explicit split/merge rules? | Product | Open |
| OQ-004 | What is the default quotation parameter catalog? | Product | **Closed** — Material type and weight or cost, estimated print time, electricity or machine-hour rate, print-preparation labor, post-processing labor estimate, markup, finishing (FR-028); taxes on ERP conversion (BR-012). |
| OQ-005 | Is filament or material consumption from ERP stock in MVP, or only time and price parameters until telemetry is added? | Product | **Closed** — Manual material parameters in quotations are MVP; automatic consumption from slicer or printer telemetry posting to ERP stock is Future Scope. |
| OQ-006 | Is AdditiveOps a standalone sellable product (like Zeus) or primarily an implementation vertical package? | Commercial / Product | Open |
| OQ-007 | Is native mobile for shop-floor post-processing time capture required in MVP, or is desk/shared station enough? | Product | Open |
| OQ-008 | Are printer-error and sync-failure notifications in-product lists only, or push/email alerts in MVP? | Product | Open |
| OQ-009 | Who may formally waive a required post-processing step — manager only, or also administrator? | Product | Open |
| OQ-010 | For partial shipments on multi-quantity channel orders, how should jobs and channel sync behave? | Product | Open |
| OQ-011 | After OctoPrint, which printer ecosystems should ship next (Bambu, Prusa, Klipper, vendor cloud)? | Product | Open |
| OQ-012 | What is the priority order for additional ecommerce channels (Zoho Commerce, Odoo storefront, Amazon, PrestaShop)? | Product | Open |
| OQ-013 | What is the minimum viable scope for computer-vision print failure detection (camera coverage, alert workflow, human confirmation)? | Product | Open |

---

## 27. Traceability Matrix

| Objective | FR IDs | BR IDs | Acceptance criteria |
|---|---|---|---|
| Single production pipeline | FR-008–FR-011, FR-021, FR-023–FR-024 | BR-001, BR-002, BR-008 | Channel import; duplicate refused; timeline on job |
| Live fleet visibility | FR-001–FR-006, FR-025–FR-027, FR-029 | BR-003, BR-004, BR-010 | Fleet view; OctoPrint connect; utilization breakup; capability refusal; maintenance block |
| Configurable quotations | FR-012–FR-016, FR-028, FR-031 | BR-005, BR-009, BR-012 | Parameter build-up; default catalog; snapshot; convert to job; ERP taxes |
| Post-processing time | FR-017–FR-020, FR-022 | BR-006, BR-007 | Actual per step; Ready to Ship gate |
| Operator shop-floor control | FR-030 | BR-013 | Operational status updates with audit |
| Channel fulfillment sync | FR-011 | BR-008 | Sync after ERP-confirmed delivery |
| Extend existing ERP | FR-024, FR-026 | BR-001 | Sales order, work order, delivery links |

---

## 28. Final Product Definition

AdditiveOps MVP is the 3D print farm layer on ERPNext that runs one **production job** from **Etsy, Shopify, WooCommerce, or custom quotation** through **OctoPrint-compatible live printer assignment**, **post-processing with planned and actual time**, and **ERP-confirmed shipment** with **channel fulfillment sync** — without a parallel unofficial order book. Custom quotations use a defined cost model (material, electricity or machine rate, print-preparation and post-processing labor, markup, finishing) with **taxes on ERP conversion**; operators can **update operational job status** on the floor. Managers and coordinators work at the ERP desk. It does not replace financials, CRM, or core manufacturing semantics, and it does not slice models or manage marketplace listings. **Slicer integration, repair and maintenance logs, uptime/OEE, Home Assistant, computer-vision failure detection, automatic material telemetry, and additional ecommerce channels** are Future Scope per the requirements-alignment table (Section 5); OQ-002–OQ-003 and OQ-006–OQ-013 remain open for delivery detail.
