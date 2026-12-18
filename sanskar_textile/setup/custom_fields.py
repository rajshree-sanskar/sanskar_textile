import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

VERTICALS = "\nWarp Knitting\nCircular Knitting\nElastic (Narrow Woven)\nEmbroidery\nDigital Printing (Sublimation)\nLamination / Molding\nTorchon Lace\nFabric Dyeing\nSpinning\nWeaving\nWet Processing\nFabric Printing\nGarment Export\nGarment Brand Selling"
PLANTS = "\nSurat\nDaman\nMumbai"


def ensure_item_views():
	"""Item saved views that keep the Status column (Template / Variant labels). ERPNext's own saved views (Templates, Stock Items ...) define their own columns without it."""
	import json
	cols = lambda *extra: json.dumps([{"fieldname": f} for f in ("item_name", "status_field", "item_group", "stock_uom", *extra, "item_code")])
	views = [("All Items (Templates & Variants)", [["Item", "disabled", "=", 0]], cols("variant_of"), 8),
		("Style Templates", [["Item", "disabled", "=", 0], ["Item", "has_variants", "=", 1]], cols(), 9),
		("Size Variants", [["Item", "disabled", "=", 0], ["Item", "variant_of", "is", "set"]], cols("variant_of"), 10)]
	for name, filters, columns, order in views:
		if frappe.db.exists("List Filter", {"reference_doctype": "Item", "filter_name": name, "for_user": ""}):
			continue
		frappe.get_doc({"doctype": "List Filter", "filter_name": name, "reference_doctype": "Item", "for_user": "", "is_standard": 0, "layout_order": order,
			"filters": json.dumps(filters), "columns": columns, "sort_field": "item_name", "sort_order": "asc"}).insert(ignore_permissions=True)


def ensure():
	f = lambda name, label, ft="Data", after=None, **kw: dict(fieldname=name, label=label, fieldtype=ft, insert_after=after, **kw)
	fields = {
		"Item": [
			f("tx_section", "Textile", "Section Break", "item_name", collapsible=1),
			f("tx_vertical", "Vertical", "Select", "tx_section", options=VERTICALS),
			f("tx_style_no", "Style No", "Data", "tx_vertical", search_index=1),
			f("tx_season", "Season", "Data", "tx_style_no"),
			f("tx_col", "", "Column Break", "tx_season"),
			f("tx_composition", "Composition", "Data", "tx_col"),
			f("tx_gsm", "GSM", "Float", "tx_composition"),
			f("tx_fabric_width", "Fabric Width (inch)", "Float", "tx_gsm"),
			f("tx_shrinkage_pct", "Standard Shrinkage %", "Percent", "tx_fabric_width"),
			f("tx_colours", "Colour Options", "Small Text", "tx_shrinkage_pct"),
		],
		"Batch": [
			f("tx_section", "Textile Roll / Lot", "Section Break", "item", collapsible=0),
			f("tx_roll_no", "Roll No", "Data", "tx_section"),
			f("tx_shade", "Shade", "Data", "tx_roll_no"),
			f("tx_supplier_lot", "Supplier Lot", "Data", "tx_shade"),
			f("tx_col", "", "Column Break", "tx_supplier_lot"),
			f("tx_width", "Width (inch)", "Float", "tx_col"),
			f("tx_shrinkage", "Shrinkage %", "Percent", "tx_width"),
			f("tx_qc_status", "QC Status", "Select", "tx_shrinkage", options="\nPending\nPassed\nHold\nRejected", in_list_view=1, in_standard_filter=1),
		],
		"Warehouse": [f("tx_plant", "Plant", "Select", "warehouse_name", options=PLANTS, in_standard_filter=1)],
		"BOM": [
			f("tx_bom_stage", "BOM Stage", "Select", "item", options="\nSample\nBulk", in_standard_filter=1, description="Sample BOM is made for buyer approval; Bulk BOM is made from it once the order is confirmed"),
			f("tx_sample_status", "Sample Status", "Select", "tx_bom_stage", options="\nIn Development\nSent for Approval\nApproved\nRejected", allow_on_submit=1, depends_on="eval:doc.tx_bom_stage=='Sample'", in_standard_filter=1),
			f("tx_sample_bom", "Converted From Sample BOM", "Link", "tx_sample_status", options="BOM", read_only=1, depends_on="eval:doc.tx_bom_stage=='Bulk'"),
			f("tx_scrap_section", "Scrap Calculation", "Section Break", "secondary_items", collapsible=1),
			f("tx_cutting_efficiency", "Marker / Cutting Efficiency %", "Percent", "tx_scrap_section", description="Share of the gross fabric that ends up in the garment; the rest is cutting waste"),
			f("tx_scrap_item", "Scrap Item", "Link", "tx_cutting_efficiency", options="Item"),
			f("tx_scrap_calc", "Calculation", "Small Text", "tx_scrap_item", read_only=1),
		],
		"Job Card": [
			f("subject", "Subject", "Data", "operation", read_only=1, hidden=1),
			f("color", "Colour", "Data", "subject", read_only=1, hidden=1),
			f("progress", "Progress", "Percent", "color", read_only=1, hidden=1),
		],
		"Employee": [
			f("tx_plant", "Plant", "Select", "company", options=PLANTS, in_standard_filter=1),
			f("tx_vertical", "Vertical", "Select", "tx_plant", options=VERTICALS, in_standard_filter=1),
			f("tx_skill", "Primary Skill / Operation", "Data", "tx_vertical"),
		],
		"Workstation": [
			f("tx_plant", "Plant", "Select", "workstation_type", options=PLANTS, in_standard_filter=1),
			f("tx_vertical", "Vertical", "Select", "tx_plant", options=VERTICALS),
		],
		"Work Order": [
			f("tx_routing", "Routing", "Link", "bom_no", options="Routing", read_only=1, in_standard_filter=1),
			f("tx_plant", "Plant", "Select", "company", options=PLANTS, in_standard_filter=1),
			f("tx_vertical", "Vertical", "Select", "tx_plant", options=VERTICALS, in_standard_filter=1),
			f("tx_stage", "Process Stage", "Select", "tx_vertical", options="\nSpinning\nWeaving\nKnitting\nDyeing\nDecoration\nCutting & Stitching\nFinishing & Packing"),
		],
		"Sales Order": [
			f("tx_section", "Textile", "Section Break", "po_no"),
			f("tx_vertical", "Vertical", "Select", "tx_section", options=VERTICALS),
			f("tx_season", "Season", "Data", "tx_vertical"),
			f("tx_export_order", "Export Order", "Check", "tx_season"),
		],
		"Purchase Receipt Item": [f("tx_supplier_lot", "Supplier Lot", "Data", "batch_no")],
	}
	w = lambda name, label, ft="Data", after=None, **kw: f(name, label, ft, after, **kw)
	fields["Sales Order"].append(f("tx_order_type", "Order Type", "Select", "tx_export_order", options="\nSales Order\nInternal Customer Order\nStock Order\nCustomer Job Work\nWarping Job Work", in_standard_filter=1))
	fields["Work Order"] += [
		f("tx_batch_section", "Dyeing / Knitting Batch", "Section Break", "tx_stage", collapsible=1),
		f("tx_job_work_type", "Job Work Type", "Select", "tx_batch_section", options="\nOutside Customer\nInternal", in_standard_filter=1),
		f("tx_batch_status", "Batch Status", "Select", "tx_job_work_type", options="\nPlanned\nPre-setting\nIn Process\nFaulty Review\nFOB Sent\nFOB Approved\nFOB Rejected\nPacked\nDispatched\nReprocessed", in_standard_filter=1),
		f("tx_fast_moving", "Fast-moving (Reprocess)", "Check", "tx_batch_status", description="Highlighted red: re-entered after a Faulty review"),
		f("tx_reprocess_of", "Reprocess Of", "Link", "tx_fast_moving", options="Work Order", read_only=1),
		f("tx_batch_col", "", "Column Break", "tx_reprocess_of"),
		f("tx_lab_dip", "Approved Lab Dip", "Link", "tx_batch_col", options="Lab Dip"),
		f("tx_presetting", "Pre-setting Required", "Check", "tx_lab_dip"),
		f("tx_qa_required", "Final QA For This Batch", "Check", "tx_presetting"),
		f("tx_fob_required", "FOB Approval Required", "Check", "tx_qa_required"),
		f("tx_fob_status", "FOB Status", "Select", "tx_fob_required", options="\nNot Required\nFOB Sent\nFOB Approved\nFOB Rejected"),
		f("tx_beam_set", "Beam Set No", "Data", "tx_fob_status"),
	]
	fields["Job Card"] += [
		f("tx_faulty", "Faulty", "Check", "progress", read_only=1, allow_on_submit=1, in_standard_filter=1),
		f("tx_faulty_reason", "Faulty Reason", "Small Text", "tx_faulty", read_only=1, allow_on_submit=1),
	]
	fields["Batch"] += [
		f("tx_ownership", "Ownership", "Select", "tx_qc_status", options="Own\nCustomer", default="Own", in_standard_filter=1),
		f("tx_customer", "Customer", "Link", "tx_ownership", options="Customer"),
	]
	fields["Workstation"] += [
		f("tx_chamber_capacity_kg", "Chamber / Batch Capacity (kg)", "Float", "tx_vertical"),
		f("tx_batches_per_day", "Batches Per Day", "Int", "tx_chamber_capacity_kg", default="3"),
	]
	fields["Batch"] += [
		f("tx_beam_section", "Warp Beam", "Section Break", "tx_customer", collapsible=1, depends_on="eval:doc.tx_beam_status"),
		f("tx_beam_status", "Beam Status", "Select", "tx_beam_section", options="\nCreated\nQC Hold\nAccepted\nSet Assigned\nOn Machine\nResidual\nClosed\nRejected", in_standard_filter=1),
		f("tx_beam_set", "Beam Set No", "Data", "tx_beam_status", in_standard_filter=1),
		f("tx_beam_method", "Warping Method", "Select", "tx_beam_set", options="\nSection\nPattern"),
		f("tx_beam_route", "Warping Route", "Select", "tx_beam_method", options="\nIn-house\nOutside Job Work"),
		f("tx_beam_warper", "Outside Warper", "Link", "tx_beam_route", options="Supplier"),
		f("tx_beam_col", "", "Column Break", "tx_beam_warper"),
		f("tx_beam_ends", "Ends", "Int", "tx_beam_col"),
		f("tx_beam_length_m", "Beam Length (m)", "Float", "tx_beam_ends"),
		f("tx_beam_reuse", "Times Reused", "Int", "tx_beam_length_m", read_only=1),
	]
	fields["Non Conformance"] = [
		f("tx_section", "Dyeing / Knitting Batch", "Section Break", "details", collapsible=0),
		f("tx_work_order", "Batch (Work Order)", "Link", "tx_section", options="Work Order", in_standard_filter=1),
		f("tx_job_card", "Job Card", "Link", "tx_work_order", options="Job Card"),
		f("tx_gate", "Process Gate", "Link", "tx_job_card", options="Operation"),
		f("tx_source", "Raised From", "Select", "tx_gate", options="\nGate Faulty\nShade Not OK\nQA Out of Spec\nFOB Rejected"),
		f("tx_col", "", "Column Break", "tx_source"),
		f("tx_decision", "Review Result", "Select", "tx_col", options="\nPending\nFaulty-OK\nReprocess", default="Pending", in_standard_filter=1),
		f("tx_resume_gate", "Resume At Gate", "Link", "tx_decision", options="Operation", depends_on="eval:doc.tx_decision=='Faulty-OK'"),
		f("tx_new_work_order", "New Batch (Reprocess)", "Link", "tx_resume_gate", options="Work Order", depends_on="eval:doc.tx_decision=='Reprocess'"),
	]
	create_custom_fields(fields, update=True)
	ensure_item_views()
