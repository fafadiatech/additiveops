# AdditiveOps

<p align="center">
  <img src="logo.png" alt="AdditiveOps" width="200" />
</p>

**The 3D print farm operations layer for businesses already running ERPNext.**

AdditiveOps unifies live printer fleet management, multi-channel order intake, custom quotations, production scheduling, and post-processing tracking — so a print farm runs from one auditable pipeline instead of a pile of marketplace tabs, slicer apps, and spreadsheets.

---

## The Problem

Running a multi-printer shop means juggling things that don't talk to each other:

- Orders land from Etsy, Shopify, WooCommerce, email, and DMs with no single production queue.
- Printer status lives in slicer apps, vendor clouds, or a walk down the aisle — there's no farm-wide view of capacity, errors, or bottlenecks.
- Custom-job quotes get built in spreadsheets with formulas that drift; post-processing labor and finishing time are easy to forget until the job is already late.
- Post-processing is invisible until shipping slips, so lead times are unreliable and the true cost of a job is a guess.
- Fulfillment status has to be updated by hand on every sales channel after the package leaves the bench.

AdditiveOps exists to give one pipeline from demand to delivery, with ERPNext staying the official book for money, stock, and shipping.

---

## One Production Job, Start to Finish

Every order — whether it arrives from a sales channel or starts as a custom quote — becomes a **production job** that moves through:

```
Quote / Order → Printer Assignment → Live Print → Post-Processing → Ready to Ship → Shipped
```

The printer fleet is live capacity. ERPNext is the system of record for everything financial, stock-related, or shipping-related. AdditiveOps doesn't replace any of that — it's an additive layer that extends existing sales orders, work orders, and delivery notes rather than inventing a second, unofficial order book.

---

## What AdditiveOps Does

### Live Printer Fleet
Register each printer — as an ERPNext **Workstation** — with its location, supported materials, and build volume. Connect **OctoPrint-compatible** printers for live status and print-progress monitoring. A fleet dashboard shows every printer as idle, printing, paused, error, maintenance, or offline, with utilization and a count of jobs waiting to be assigned. A printer flagged for maintenance can't be handed new work until it's cleared.

### Multi-Channel Order Intake
Connect **Etsy, Shopify, and WordPress WooCommerce**. Paid orders import automatically into linked production jobs — the same channel order is never imported twice. Once ERPNext confirms a shipment, fulfillment status syncs back to the channel it came from.

### Configurable Custom Quotations
Build quotes on ERPNext's own **Quotation**, extended with an admin-defined parameter catalog: material type and weight or cost, estimated print time, electricity or machine-hour rate, print-preparation labor, post-processing labor, markup, and finishing. The price build-up is always visible, and every saved quotation keeps a snapshot of the exact parameters and values used — so changing the catalog later never rewrites history. Accepted quotes convert straight into a sales order and production job the usual ERPNext way, with taxes applied on conversion.

### Capability-Aware Job Assignment
A job can only be assigned to a printer that actually supports its material and fits its build volume. If a printer goes into error or offline mid-print, the exception is visible everywhere and the job can be reassigned, with the prior assignment kept in history.

### Post-Processing Time Tracking
Finishing steps (support removal, sanding, painting, assembly, packaging) run through ERPNext's own **Work Order / Job Card** routing, so planned-vs-actual time is tracked the same way the rest of your shop floor already works. A job can't reach **Ready to Ship** until every required step is complete or formally waived with a recorded reason.

### Shop-Floor Status Updates
Operators can update a job's operational status (awaiting materials, on hold, reprint needed) with a mandatory reason, without bypassing the post-processing or shipment gates underneath it.

### One Job, One Timeline
Every production job shows a single timeline: where it came from (channel or quote), who it's assigned to, live print progress, post-processing steps, and shipment — no side spreadsheet required to answer "where is this job right now?"

---

## Who It's For

- **Print farm owners** who need utilization, backlog, and margin visibility without chasing spreadsheets.
- **Production managers** who assign jobs, balance the fleet, and clear errors and post-processing bottlenecks.
- **Machine operators** who monitor assigned printers, acknowledge errors, and update job status from the floor.
- **Post-processing technicians** who do the finishing work and log actual time per step.
- **Quoting coordinators** who build custom quotes and convert accepted ones into orders.
- **ERP administrators** who install AdditiveOps, connect channels and printers, and maintain the quotation and post-processing templates.

All of this is used from the existing ERPNext desk — there's no separate AdditiveOps website or portal to log into.

---

## What AdditiveOps Is Not

- It does not replace ERPNext's financials, CRM, HR, or core stock and manufacturing logic — those stay exactly as they are.
- It does not slice models, generate G-code, host CAD files, or repair print files.
- It does not manage marketplace listings, SEO, or catalog publishing on connected channels.
- It does not auto-quote from an uploaded model without a human reviewing it first.

Slicer integration, structured printer maintenance/repair logs, uptime and OEE metrics, Home Assistant integration, computer-vision failure detection, and additional sales channels beyond Etsy/Shopify/WooCommerce are planned for later, not in this release.

---

## Getting Started

AdditiveOps is a Frappe/ERPNext custom app and ships with a self-contained Docker setup for local development (see the `Makefile` for the full set of commands):

```bash
cp .env.example .env          # set DB_PASSWORD / ADMIN_PASSWORD
echo "127.0.0.1  additiveops.localhost" | sudo tee -a /etc/hosts
make install                  # build image → start services → create site
```

Then open `http://additiveops.localhost:8080` and log in as `Administrator`.

---

## Built On

AdditiveOps is a custom application for [ERPNext](https://erpnext.com/) and the [Frappe Framework](https://frappeframework.com/) (v16). ERPNext provides the battle-tested financials, stock, manufacturing, and selling foundation — AdditiveOps adds the print-farm layer on top without touching the core.

That extends to the data model itself: wherever ERPNext already has the concept, AdditiveOps reuses it rather than building a parallel version —

| Print-farm concept | Lives on |
|---|---|
| A printer | ERPNext **Workstation** (+ connectivity and build-volume fields) |
| A finishing step, planned vs. actual time | ERPNext **Work Order / Job Card** (+ a waiver field) |
| A custom quote and its price build-up | ERPNext **Quotation** (+ parameter and price-component tables) |

Only what's genuinely new to a print farm gets its own doctype: **Production Job** (the thread from demand to shipment), **Channel Order** (import ledger for Etsy/Shopify/WooCommerce), **Sales Channel**, and the **Quotation Parameter** catalog.

Full product requirements: [additive-ops.md](additive-ops.md).

---

## License

MIT
