"""Demo/dev data so a fresh `make install` has something to work with.

Idempotent by construction (every insert is guarded by a frappe.db.exists check) and
called only from after_install (see install.py) - never after_migrate - so deliberately
deleted demo rows don't come back on every `bench migrate`.

The BOM / Work Order / Job Card pipeline is the demo centerpiece, so it seeds three
products at three different pipeline stages rather than one static example:

- Custom Articulated Dragon - fully through the pipeline, every post-processing Job
  Card completed with a logged actual time (planned vs actual, FR-020), Production Job
  Shipped.
- Phone Stand - Custom Logo - mid pipeline: one step done, one step actively being
  worked (an open time log, no end yet), one step not started. Production Job
  Post-Processing.
- Cosplay Helmet Panel - demonstrates a formally waived post-processing step (BR-007):
  Support Removal is waived with a recorded reason instead of completed.
"""

import json

from datetime import date

import frappe
from frappe.utils import add_to_date, now_datetime, nowdate

ITEM_GROUP_NAME = "3D Printing Materials"
UOM_NAME = "Gram"
MATERIALS = ["PLA Filament", "PETG Filament", "ABS Filament", "TPU Filament"]
CUSTOMERS = ["Jordan Rivera", "Northside Robotics Club"]

FINISHED_GOOD_ITEM_GROUP = "3D Printed Products"
FINISHED_GOOD_UOM = "Nos"
POST_PROCESSING_WORKSTATION = "Post-Processing Bench 01"

WORKSTATIONS = [
	{
		"workstation_name": "Printer 01 - Prusa MK4",
		"status": "Production",
		"additiveops_connection_url": "http://octoprint-printer-01.local",
		"additiveops_build_volume_x": 250,
		"additiveops_build_volume_y": 210,
		"additiveops_build_volume_z": 220,
		"material_names": MATERIALS[:2],
	},
	{
		"workstation_name": "Printer 02 - Bambu X1C",
		"status": "Production",
		"additiveops_connection_url": "http://octoprint-printer-02.local",
		"additiveops_build_volume_x": 256,
		"additiveops_build_volume_y": 256,
		"additiveops_build_volume_z": 256,
		"material_names": MATERIALS,
	},
	{
		"workstation_name": "Printer 03 - Ender 3 V3",
		"status": "Maintenance",
		"additiveops_connection_url": "http://octoprint-printer-03.local",
		"additiveops_build_volume_x": 220,
		"additiveops_build_volume_y": 220,
		"additiveops_build_volume_z": 250,
		"additiveops_is_under_maintenance": 1,
		"additiveops_maintenance_reason": "Nozzle replacement in progress.",
		"material_names": MATERIALS[:1],
	},
	{
		"workstation_name": "Printer 04 - Ender 3 V3",
		"status": "Idle",
		"additiveops_connection_url": "http://octoprint-printer-04.local",
		"additiveops_build_volume_x": 220,
		"additiveops_build_volume_y": 220,
		"additiveops_build_volume_z": 250,
		"material_names": MATERIALS[:2],
	},
]

# Default quotation parameter catalog, FR-028.
QUOTATION_PARAMETERS = [
	{"parameter_name": "Material Type", "input_type": "Data", "unit": "", "is_required": 1, "default_value": "PLA", "sort_order": 10},
	{"parameter_name": "Material Weight", "input_type": "Float", "unit": "g", "is_required": 1, "default_value": "50", "sort_order": 20},
	{"parameter_name": "Estimated Print Time", "input_type": "Float", "unit": "hr", "is_required": 1, "default_value": "2", "sort_order": 30},
	{"parameter_name": "Electricity / Machine-Hour Rate", "input_type": "Currency", "unit": "USD/hr", "is_required": 1, "default_value": "2.50", "sort_order": 40},
	{"parameter_name": "Print-Preparation Labor", "input_type": "Currency", "unit": "USD", "is_required": 0, "default_value": "5", "sort_order": 50},
	{"parameter_name": "Post-Processing Labor Estimate", "input_type": "Currency", "unit": "USD", "is_required": 0, "default_value": "10", "sort_order": 60},
	{"parameter_name": "Markup", "input_type": "Float", "unit": "%", "is_required": 1, "default_value": "25", "sort_order": 70},
	{"parameter_name": "Finishing", "input_type": "Data", "unit": "", "is_required": 0, "default_value": "None", "sort_order": 80},
]

SALES_CHANNELS = [
	{"channel_name": "Etsy - Print Farm Store", "channel_type": "Etsy", "store_url": "https://www.etsy.com/shop/demo-print-farm"},
	{"channel_name": "Shopify - Direct Storefront", "channel_type": "Shopify", "store_url": "https://demo-print-farm.myshopify.com"},
	{"channel_name": "WooCommerce - Company Site", "channel_type": "WooCommerce", "store_url": "https://printfarm.example.com"},
]

# All post-processing steps used anywhere below. A product's BOM only references the
# subset it actually needs (e.g. the phone stand skips Support Removal and Painting).
OPERATIONS_MASTER = [
	("Support Removal", 15),
	("Sanding", 20),
	("Painting", 30),
	("Assembly", 10),
	("Packaging", 10),
]

# One row per demo product. `job_card_profile` maps operation name -> completion state:
#   ("completed", actual_minutes)      - time logged and the Job Card submitted
#   ("in_progress", None)              - a time log started, nothing logged yet (still open)
#   ("waived", reason)                 - additiveops_is_waived set instead of completed
#   ("open", None) / omitted           - left untouched (Job Card stays Open)
DEMO_PRODUCTS = [
	{
		"item": "Custom Articulated Dragon",
		"item_group": FINISHED_GOOD_ITEM_GROUP,
		"material": "PLA Filament",
		"material_qty": 50,
		"operations": [("Support Removal", 15), ("Sanding", 20), ("Painting", 30), ("Assembly", 10), ("Packaging", 10)],
		"workstation": "Printer 04 - Ender 3 V3",
		"channel": "Etsy - Print Farm Store",
		"channel_ref": "ETSY-DEMO-1001",
		"customer": "Jordan Rivera",
		"job_status": "Shipped",
		"job_card_profile": {
			"Support Removal": ("completed", 18),
			"Sanding": ("completed", 25),
			"Painting": ("completed", 28),
			"Assembly": ("completed", 12),
			"Packaging": ("completed", 9),
		},
	},
	{
		"item": "Cosplay Helmet Panel",
		"item_group": FINISHED_GOOD_ITEM_GROUP,
		"material": "ABS Filament",
		"material_qty": 120,
		"operations": [("Support Removal", 25), ("Sanding", 40), ("Painting", 45), ("Assembly", 15), ("Packaging", 10)],
		"workstation": "Printer 02 - Bambu X1C",
		"channel": "WooCommerce - Company Site",
		"channel_ref": "WOO-DEMO-3001",
		"customer": "Jordan Rivera",
		"job_status": "Post-Processing",
		"job_card_profile": {
			"Support Removal": (
				"waived",
				"Slicer generated minimal supports; visually inspected clean. Waived per BR-007 instead of billing removal time.",
			),
			"Sanding": ("open", None),
			"Painting": ("open", None),
			"Assembly": ("open", None),
			"Packaging": ("open", None),
		},
	},
	{
		# Listed last: its Assembly step leaves an open-ended time log (no to_time),
		# which would otherwise overlap any later product's logged time on this same
		# shared post-processing bench.
		"item": "Phone Stand - Custom Logo",
		"item_group": FINISHED_GOOD_ITEM_GROUP,
		"material": "PETG Filament",
		"material_qty": 30,
		"operations": [("Sanding", 10), ("Assembly", 5), ("Packaging", 5)],
		"workstation": "Printer 01 - Prusa MK4",
		"channel": "Shopify - Direct Storefront",
		"channel_ref": "SHOPIFY-DEMO-2001",
		"customer": "Northside Robotics Club",
		"job_status": "Post-Processing",
		"job_card_profile": {
			"Sanding": ("completed", 12),
			"Assembly": ("in_progress", None),
			"Packaging": ("open", None),
		},
	},
]


def run():
	company = ensure_company()
	item_group = ensure_item_group()
	uom = ensure_uom(UOM_NAME)
	ensure_materials(item_group, uom)
	ensure_customers()
	ensure_workstations()
	ensure_quotation_parameters()
	ensure_sales_channels(company)
	ensure_manufacturing_settings()
	ensure_post_processing_workstation()
	ensure_operations()
	# All demo products share one post-processing bench, so their Job Card time logs
	# must not overlap in wall-clock time - thread one advancing cursor across products.
	cursor = add_to_date(now_datetime(), hours=-12)
	for product in DEMO_PRODUCTS:
		cursor = ensure_demo_product_pipeline(company, product, cursor)
	frappe.db.commit()


def ensure_company():
	"""Reuse whatever company setup already exists (real deployments install AdditiveOps
	onto an already-configured ERPNext per the PRD); only stand up a minimal one from
	scratch when the site truly has none yet."""
	existing = frappe.db.get_single_value("Global Defaults", "default_company")
	if existing:
		return existing

	existing = frappe.db.get_value("Company", {}, "name", order_by="creation asc")
	if existing:
		frappe.db.set_single_value("Global Defaults", "default_company", existing)
		return existing

	name = "Additive Ops Labs"
	frappe.get_doc({
		"doctype": "Company",
		"company_name": name,
		"abbr": "AOL",
		"default_currency": "USD",
		"country": "United States",
		"create_chart_of_accounts_based_on": "Standard Template",
		"chart_of_accounts": "Standard",
	}).insert(ignore_permissions=True)
	frappe.db.set_single_value("Global Defaults", "default_company", name)
	ensure_fiscal_years()
	return name


def ensure_fiscal_years():
	year = date.today().year
	for y in (year, year + 1):
		fy_name = str(y)
		if frappe.db.exists("Fiscal Year", fy_name):
			continue
		frappe.get_doc({
			"doctype": "Fiscal Year",
			"year": fy_name,
			"year_start_date": date(y, 1, 1),
			"year_end_date": date(y, 12, 31),
		}).insert(ignore_permissions=True)


def ensure_item_group(name=ITEM_GROUP_NAME, parent_candidates=("Raw Material", "All Item Groups")):
	if frappe.db.exists("Item Group", name):
		return name

	parent = None
	for candidate in parent_candidates:
		if frappe.db.exists("Item Group", candidate):
			parent = candidate
			break
	if not parent:
		frappe.get_doc({
			"doctype": "Item Group",
			"item_group_name": "All Item Groups",
			"is_group": 1,
		}).insert(ignore_permissions=True)
		parent = "All Item Groups"

	frappe.get_doc({
		"doctype": "Item Group",
		"item_group_name": name,
		"parent_item_group": parent,
		"is_group": 0,
	}).insert(ignore_permissions=True)
	return name


def ensure_uom(uom_name):
	if not frappe.db.exists("UOM", uom_name):
		frappe.get_doc({"doctype": "UOM", "uom_name": uom_name}).insert(ignore_permissions=True)
	return uom_name


def ensure_materials(item_group, uom):
	for item_code in MATERIALS:
		if frappe.db.exists("Item", item_code):
			continue
		frappe.get_doc({
			"doctype": "Item",
			"item_code": item_code,
			"item_name": item_code,
			"item_group": item_group,
			"stock_uom": uom,
			"is_stock_item": 1,
		}).insert(ignore_permissions=True)


def ensure_customers():
	for customer_name in CUSTOMERS:
		if frappe.db.exists("Customer", customer_name):
			continue
		frappe.get_doc({
			"doctype": "Customer",
			"customer_name": customer_name,
			"customer_type": "Individual",
		}).insert(ignore_permissions=True)


def ensure_workstations():
	for printer in WORKSTATIONS:
		printer = dict(printer)
		name = printer["workstation_name"]
		if frappe.db.exists("Workstation", name):
			continue
		material_names = printer.pop("material_names")
		printer["additiveops_connection_type"] = "OctoPrint"
		printer["additiveops_supported_materials"] = [{"material": m} for m in material_names]
		frappe.get_doc({"doctype": "Workstation", **printer}).insert(ignore_permissions=True)


def ensure_quotation_parameters():
	for param in QUOTATION_PARAMETERS:
		if frappe.db.exists("Quotation Parameter", param["parameter_name"]):
			continue
		frappe.get_doc({
			"doctype": "Quotation Parameter",
			"affects_price": 1,
			"is_active": 1,
			**param,
		}).insert(ignore_permissions=True)


def ensure_sales_channels(company):
	for channel in SALES_CHANNELS:
		if frappe.db.exists("Sales Channel", channel["channel_name"]):
			continue
		frappe.get_doc({
			"doctype": "Sales Channel",
			"company": company,
			"is_active": 1,
			**channel,
		}).insert(ignore_permissions=True)


def ensure_manufacturing_settings():
	"""BOM operations (and the Job Cards they generate for post-processing steps,
	FR-017/FR-018/FR-019) require this switched on."""
	if not frappe.db.get_single_value("Manufacturing Settings", "enable_operations_and_job_cards"):
		frappe.db.set_single_value("Manufacturing Settings", "enable_operations_and_job_cards", 1)


def ensure_post_processing_workstation():
	if not frappe.db.exists("Workstation", POST_PROCESSING_WORKSTATION):
		frappe.get_doc({
			"doctype": "Workstation",
			"workstation_name": POST_PROCESSING_WORKSTATION,
			"status": "Idle",
			"description": "Finishing bench for support removal, sanding, painting, assembly, and packaging.",
		}).insert(ignore_permissions=True)
	return POST_PROCESSING_WORKSTATION


def ensure_operations():
	for operation_name, minutes in OPERATIONS_MASTER:
		if frappe.db.exists("Operation", operation_name):
			continue
		frappe.get_doc({
			"doctype": "Operation",
			"name": operation_name,
			"workstation": POST_PROCESSING_WORKSTATION,
			"total_operation_time": minutes,
		}).insert(ignore_permissions=True)


def _pick_warehouse(company, kind_hints):
	"""Best-effort pick of a non-group warehouse for `company`, preferring one whose
	name matches a hint (e.g. "Finished Goods", "Work In Progress", "Stores") -
	those are auto-created by ERPNext when the Company doc is inserted, but a
	pre-existing company may name them differently."""
	warehouses = frappe.get_all(
		"Warehouse", filters={"company": company, "is_group": 0}, pluck="name"
	)
	if not warehouses:
		return None
	for hint in kind_hints:
		for w in warehouses:
			if hint.lower() in w.lower():
				return w
	return warehouses[0]


def ensure_finished_good_item(item, item_group):
	if not frappe.db.exists("Item Group", item_group):
		parent = "Products" if frappe.db.exists("Item Group", "Products") else "All Item Groups"
		frappe.get_doc({
			"doctype": "Item Group",
			"item_group_name": item_group,
			"parent_item_group": parent,
			"is_group": 0,
		}).insert(ignore_permissions=True)

	uom = ensure_uom(FINISHED_GOOD_UOM)

	if not frappe.db.exists("Item", item):
		frappe.get_doc({
			"doctype": "Item",
			"item_code": item,
			"item_name": item,
			"item_group": item_group,
			"stock_uom": uom,
			"is_stock_item": 1,
		}).insert(ignore_permissions=True)
	return item


def ensure_bom(item, company, material, material_qty, operations):
	"""Returns (bom_name, created)."""
	existing = frappe.db.get_value("BOM", {"item": item, "is_active": 1, "docstatus": 1}, "name")
	if existing:
		return existing, False

	currency = frappe.get_cached_value("Company", company, "default_currency")
	bom = frappe.get_doc({
		"doctype": "BOM",
		"item": item,
		"company": company,
		"currency": currency,
		"quantity": 1,
		"with_operations": 1,
		"items": [{
			"item_code": material,
			"qty": material_qty,
			"uom": UOM_NAME,
		}],
		"operations": [
			{"operation": op, "workstation": POST_PROCESSING_WORKSTATION, "time_in_mins": minutes}
			for op, minutes in operations
		],
	})
	bom.insert(ignore_permissions=True)
	bom.submit()
	return bom.name, True


def ensure_work_order(item, bom_name, company):
	"""Returns (work_order_name, created)."""
	existing = frappe.db.get_value(
		"Work Order", {"production_item": item, "bom_no": bom_name, "docstatus": ["!=", 2]}, "name"
	)
	if existing:
		return existing, False

	fg_warehouse = _pick_warehouse(company, ["Finished Goods"])
	wip_warehouse = _pick_warehouse(company, ["Work In Progress", "WIP"])
	source_warehouse = _pick_warehouse(company, ["Stores", "Raw Material"])

	work_order = frappe.get_doc({
		"doctype": "Work Order",
		"production_item": item,
		"bom_no": bom_name,
		"company": company,
		"qty": 1,
		"fg_warehouse": fg_warehouse,
		"wip_warehouse": wip_warehouse,
		"source_warehouse": source_warehouse,
	})
	# Mirrors what the client JS does on bom_no change - without this the operations
	# (and therefore the Job Cards generated on submit) are never populated.
	work_order.set_work_order_operations()
	work_order.insert(ignore_permissions=True)
	work_order.submit()
	return work_order.name, True


def apply_job_card_profile(work_order_name, profile, cursor):
	"""Drive each Job Card under `work_order_name` to the state named in `profile`
	(see DEMO_PRODUCTS docstring for the state vocabulary). Only called right after a
	Work Order is freshly created, so this never re-runs against already-progressed
	Job Cards on a later `after_install`. Returns the advanced cursor so the caller can
	keep later products' time logs from overlapping this shared bench's earlier ones."""
	# Job Cards enforce completing operations in sequence (OperationSequenceError), so
	# they must be processed in the order the Work Order created them, not dict order.
	job_cards = frappe.get_all(
		"Job Card", filters={"work_order": work_order_name}, fields=["name", "operation"], order_by="creation asc"
	)

	for jc in job_cards:
		job_card_name = jc.name
		state, detail = profile.get(jc.operation, ("open", None))
		if state == "open":
			continue

		job_card = frappe.get_doc("Job Card", job_card_name)

		if state == "waived":
			job_card.additiveops_is_waived = 1
			job_card.additiveops_waiver_reason = detail
			job_card.additiveops_waived_by = "Administrator"
			job_card.save(ignore_permissions=True)
			continue

		from_time = cursor
		if state == "in_progress":
			job_card.append("time_logs", {"from_time": from_time})
			job_card.save(ignore_permissions=True)
			cursor = add_to_date(from_time, minutes=30)
			continue

		if state == "completed":
			actual_minutes = detail
			to_time = add_to_date(from_time, minutes=actual_minutes)
			job_card.append("time_logs", {
				"from_time": from_time,
				"to_time": to_time,
				"completed_qty": 1,
			})
			job_card.save(ignore_permissions=True)
			job_card.reload()
			job_card.submit()
			cursor = add_to_date(to_time, minutes=10)

	return cursor


def ensure_channel_order(channel, channel_ref, customer, item, material):
	existing = frappe.db.get_value("Channel Order", {"channel_order_reference": channel_ref}, "name")
	if existing:
		return existing

	payload = {
		"line_items": [{"item": item, "quantity": 1, "material": material}],
		"ship_to": {"name": customer, "country": "US"},
	}
	order = frappe.get_doc({
		"doctype": "Channel Order",
		"sales_channel": channel,
		"channel_order_reference": channel_ref,
		"order_date": nowdate(),
		"customer": customer,
		"shipping_address": f"Ship-to on file for {customer}.",
		"import_status": "Imported",
		"raw_payload": json.dumps(payload, indent=2),
	}).insert(ignore_permissions=True)
	return order.name


def ensure_production_job(order_name, customer, material, workstation, status, work_order_name):
	existing = frappe.db.get_value("Production Job", {"source_channel_order": order_name}, "name")
	if existing:
		if frappe.db.get_value("Production Job", existing, "work_order") != work_order_name:
			frappe.db.set_value("Production Job", existing, "work_order", work_order_name)
		return existing

	job = frappe.get_doc({
		"doctype": "Production Job",
		"source_type": "Channel Order",
		"source_channel_order": order_name,
		"customer": customer,
		"required_material": material,
		"status": status,
		"print_progress_percent": 100,
		"current_workstation": workstation,
		"work_order": work_order_name,
		"printer_assignments": [{
			"workstation": workstation,
			"assigned_at": now_datetime(),
			"assigned_by": "Administrator",
		}],
	}).insert(ignore_permissions=True)
	return job.name


def ensure_demo_product_pipeline(company, product, cursor):
	item = ensure_finished_good_item(product["item"], product["item_group"])
	bom_name, _ = ensure_bom(item, company, product["material"], product["material_qty"], product["operations"])
	work_order_name, wo_created = ensure_work_order(item, bom_name, company)
	order_name = ensure_channel_order(
		product["channel"], product["channel_ref"], product["customer"], item, product["material"]
	)
	ensure_production_job(
		order_name, product["customer"], product["material"], product["workstation"],
		product["job_status"], work_order_name,
	)
	if wo_created:
		cursor = apply_job_card_profile(work_order_name, product["job_card_profile"], cursor)
	return cursor
