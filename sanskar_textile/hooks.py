app_name = "sanskar_textile"
app_title = "Textile Manufacturing"
app_publisher = "Sanskar Technolab"
app_description = "Textile & garment manufacturing customizations on ERPNext"
app_email = "rajshree@sanskartechnolab.com"
app_license = "mit"

after_install = "sanskar_textile.setup.custom_fields.ensure"
after_migrate = "sanskar_textile.setup.custom_fields.ensure"

app_include_js = ["/assets/sanskar_textile/js/inspection_button.js", "/assets/sanskar_textile/js/bom_sample.js"]

override_doctype_dashboards = {
	"Work Order": "sanskar_textile.inspection_links.work_order_dashboard",
	"Stock Entry": "sanskar_textile.inspection_links.stock_entry_dashboard",
	"Purchase Receipt": "sanskar_textile.inspection_links.purchase_receipt_dashboard",
	"Batch": "sanskar_textile.inspection_links.batch_dashboard",
	"Delivery Note": "sanskar_textile.inspection_links.delivery_note_dashboard",
	"Sales Order": "sanskar_textile.inspection_links.sales_order_dashboard",
}

doc_events = {
	"Stock Entry": {
		"before_submit": "sanskar_textile.events.block_held_batches",
		"on_submit": "sanskar_textile.inspection_links.on_manufacture",
	},
	"Purchase Receipt": {"on_submit": "sanskar_textile.inspection_links.on_receipt"},
	"Delivery Note": {"before_submit": "sanskar_textile.events.block_held_batches"},
	"Work Order": {"before_validate": "sanskar_textile.events.set_work_order_routing", "validate": "sanskar_textile.events.validate_dyeing_batch"},
	"BOM": {"before_validate": "sanskar_textile.events.calculate_bom_scrap"},
	"Job Card": {
		"before_validate": "sanskar_textile.jobcard_view.set_view_fields",
		"before_update_after_submit": "sanskar_textile.jobcard_view.set_view_fields",
	},
}

for _dt in ("Sales Order", "Delivery Note", "Sales Invoice", "Material Request", "Purchase Order", "Purchase Receipt", "Purchase Invoice", "Stock Entry"):
	_h = doc_events.setdefault(_dt, {})
	_cur = _h.get("before_validate")
	_new = "sanskar_textile.events.set_plant_cost_center"
	_h["before_validate"] = [_cur, _new] if _cur else _new

override_whitelisted_methods = {
	"erpnext.manufacturing.doctype.job_card.job_card.get_job_details": "sanskar_textile.jobcard_view.get_job_details",
}

add_to_apps_screen = [
	{
		"name": "sanskar_textile",
		"logo": "/assets/frappe/images/frappe-framework-logo.svg",
		"title": "Textile Manufacturing",
		"route": "/desk/textile",
		"sequence_id": 30,
	}
]
