import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

from additiveops.setup import seed

ROLES = [
	"Print Farm Manager",
	"Operator",
	"Quoting Coordinator",
	"Post-Processing Staff",
	"ERP Administrator",
]

CUSTOM_FIELDS = {
	"Quotation": [
		{
			"fieldname": "additiveops_section",
			"fieldtype": "Section Break",
			"label": "AdditiveOps",
			"insert_after": "total",
		},
		{
			"fieldname": "additiveops_parameter_values",
			"fieldtype": "Table",
			"label": "Quotation Parameters",
			"options": "Quotation Parameter Value",
			"insert_after": "additiveops_section",
		},
		{
			"fieldname": "additiveops_price_components",
			"fieldtype": "Table",
			"label": "Price Build-Up",
			"options": "Quotation Price Component",
			"insert_after": "additiveops_parameter_values",
		},
		{
			"fieldname": "additiveops_production_job",
			"fieldtype": "Link",
			"label": "Production Job",
			"options": "Production Job",
			"read_only": 1,
			"insert_after": "additiveops_price_components",
		},
	],
	"Workstation": [
		{
			"fieldname": "additiveops_section",
			"fieldtype": "Section Break",
			"label": "AdditiveOps Connectivity",
			"insert_after": "warehouse",
		},
		{
			"fieldname": "additiveops_connection_type",
			"fieldtype": "Select",
			"label": "Connection Type",
			"options": "OctoPrint",
			"default": "OctoPrint",
			"insert_after": "additiveops_section",
		},
		{
			"fieldname": "additiveops_connection_url",
			"fieldtype": "Data",
			"label": "Connection URL",
			"insert_after": "additiveops_connection_type",
		},
		{
			"fieldname": "additiveops_api_key",
			"fieldtype": "Password",
			"label": "API Key",
			"insert_after": "additiveops_connection_url",
		},
		{
			"fieldname": "additiveops_cb_1",
			"fieldtype": "Column Break",
			"insert_after": "additiveops_api_key",
		},
		{
			"fieldname": "additiveops_build_volume_x",
			"fieldtype": "Float",
			"label": "Build Volume X (mm)",
			"insert_after": "additiveops_cb_1",
		},
		{
			"fieldname": "additiveops_build_volume_y",
			"fieldtype": "Float",
			"label": "Build Volume Y (mm)",
			"insert_after": "additiveops_build_volume_x",
		},
		{
			"fieldname": "additiveops_build_volume_z",
			"fieldtype": "Float",
			"label": "Build Volume Z (mm)",
			"insert_after": "additiveops_build_volume_y",
		},
		{
			"fieldname": "additiveops_is_under_maintenance",
			"fieldtype": "Check",
			"label": "Under Maintenance",
			"insert_after": "additiveops_build_volume_z",
		},
		{
			"fieldname": "additiveops_maintenance_reason",
			"fieldtype": "Small Text",
			"label": "Maintenance Reason",
			"depends_on": "eval:doc.additiveops_is_under_maintenance",
			"insert_after": "additiveops_is_under_maintenance",
		},
		{
			"fieldname": "additiveops_last_connection_at",
			"fieldtype": "Datetime",
			"label": "Last Connection At",
			"read_only": 1,
			"insert_after": "additiveops_maintenance_reason",
		},
		{
			"fieldname": "additiveops_last_error_message",
			"fieldtype": "Small Text",
			"label": "Last Error Message",
			"read_only": 1,
			"insert_after": "additiveops_last_connection_at",
		},
		{
			"fieldname": "additiveops_supported_materials",
			"fieldtype": "Table",
			"label": "Supported Materials",
			"options": "Workstation Supported Material",
			"insert_after": "additiveops_last_error_message",
		},
	],
	"Job Card": [
		{
			"fieldname": "additiveops_section",
			"fieldtype": "Section Break",
			"label": "AdditiveOps Waiver",
			"insert_after": "remarks",
		},
		{
			"fieldname": "additiveops_is_waived",
			"fieldtype": "Check",
			"label": "Waived",
			"insert_after": "additiveops_section",
		},
		{
			"fieldname": "additiveops_waiver_reason",
			"fieldtype": "Small Text",
			"label": "Waiver Reason",
			"depends_on": "eval:doc.additiveops_is_waived",
			"insert_after": "additiveops_is_waived",
		},
		{
			"fieldname": "additiveops_waived_by",
			"fieldtype": "Link",
			"label": "Waived By",
			"options": "User",
			"read_only": 1,
			"depends_on": "eval:doc.additiveops_is_waived",
			"insert_after": "additiveops_waiver_reason",
		},
	],
	"Sales Order": [
		{
			"fieldname": "additiveops_production_job",
			"fieldtype": "Link",
			"label": "Production Job",
			"options": "Production Job",
			"read_only": 1,
			"insert_after": "amended_from",
		},
	],
}

WORKSTATION_STATUS_EXTRA_OPTION = "Paused"


def after_install():
	_sync_setup()
	seed.run()


def after_migrate():
	_sync_setup()


def _sync_setup():
	create_roles()
	create_custom_fields(CUSTOM_FIELDS, ignore_validate=True)
	extend_workstation_status_options()


def create_roles():
	for role_name in ROLES:
		if frappe.db.exists("Role", role_name):
			continue
		frappe.get_doc({
			"doctype": "Role",
			"role_name": role_name,
			"desk_access": 1,
		}).insert(ignore_permissions=True)


def extend_workstation_status_options():
	"""Append 'Paused' to Workstation.status instead of forking the doctype."""
	meta = frappe.get_meta("Workstation")
	field = meta.get_field("status")
	current_options = (field.options or "").splitlines()
	if WORKSTATION_STATUS_EXTRA_OPTION in current_options:
		return
	frappe.make_property_setter({
		"doctype": "Workstation",
		"fieldname": "status",
		"property": "options",
		"value": "\n".join([*current_options, WORKSTATION_STATUS_EXTRA_OPTION]),
		"property_type": "Text",
	})
