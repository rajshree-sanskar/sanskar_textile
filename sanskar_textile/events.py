import frappe
from frappe import _


def _batches(row):
	if row.get("batch_no"):
		yield row.batch_no
	if row.get("serial_and_batch_bundle"):
		yield from frappe.get_all("Serial and Batch Entry", {"parent": row.serial_and_batch_bundle}, pluck="batch_no")


def block_held_batches(doc, method=None):
	"""Quality hold gate (feature 6.3): rolls/lots on hold cannot be issued to production, transferred or dispatched."""
	for row in doc.get("items") or []:
		if doc.doctype == "Stock Entry" and not row.get("s_warehouse"):
			continue
		for batch in filter(None, _batches(row)):
			if frappe.db.get_value("Batch", batch, "tx_qc_status") == "Hold":
				frappe.throw(_("Row {0}: Batch {1} is on Quality Hold. Release it via Four-Point Fabric Inspection before use.").format(row.idx, batch))


def set_work_order_routing(doc, method=None):
	"""A Work Order follows the routing of its BOM."""
	doc.tx_routing = frappe.db.get_value("BOM", doc.bom_no, "routing") if doc.bom_no else None


def calculate_bom_scrap(doc, method=None):
	"""Cutting waste: scrap qty = gross fabric x (1 - marker efficiency), booked as a Scrap secondary item valued at the scrap item's rate."""
	if not (doc.get("tx_cutting_efficiency") and doc.get("tx_scrap_item")):
		return
	fabric = [r for r in doc.items if (frappe.get_cached_value("Item", r.item_code, "item_group") or "").endswith("Fabric")]
	gross = sum(frappe.utils.flt(r.stock_qty or r.qty) for r in fabric)
	scrap = round(gross * (1 - frappe.utils.flt(doc.tx_cutting_efficiency) / 100), 6)
	uom = frappe.get_cached_value("Item", doc.tx_scrap_item, "stock_uom")
	rate = frappe.get_cached_value("Item", doc.tx_scrap_item, "valuation_rate") or 0
	doc.set("secondary_items", [r for r in doc.secondary_items if r.item_code != doc.tx_scrap_item])
	doc.append("secondary_items", {"secondary_item_type": "Scrap", "item_code": doc.tx_scrap_item, "qty": scrap, "stock_qty": scrap, "uom": uom, "stock_uom": uom,
		"conversion_factor": 1, "valuation_type": "Valuation Rate", "cost_allocation_per": 0, "process_loss_per": 0, "process_loss_qty": 0})
	doc.tx_scrap_calc = (f"Gross fabric {gross:g} {fabric[0].stock_uom if fabric else ''} x (1 - {doc.tx_cutting_efficiency:g}%) = {scrap:g} {uom} scrap per {doc.quantity:g} {doc.uom}"
		f"; at Rs {rate:g}/{uom} = Rs {scrap * rate:.2f} credited against the raw material cost")


PLANT_DOCS = ("Sales Order", "Delivery Note", "Sales Invoice", "Material Request", "Purchase Order", "Purchase Receipt", "Purchase Invoice", "Stock Entry")


def plant_cost_center(warehouse):
	plant = frappe.get_cached_value("Warehouse", warehouse, "tx_plant") if warehouse else None
	return frappe.db.get_value("Cost Center", {"cost_center_name": f"{plant} Plant", "disabled": 0}) if plant else None


def set_plant_cost_center(doc, method=None):
	"""Book each line to the cost center of the plant that owns its warehouse (Surat / Daman / Mumbai Plant)."""
	for row in doc.get("items") or []:
		wh = row.get("t_warehouse") or row.get("s_warehouse") if doc.doctype == "Stock Entry" else row.get("warehouse")
		if cc := plant_cost_center(wh):
			row.cost_center = cc



def validate_dyeing_batch(doc, method=None):
	"""Dyeing batch rules: batch size within the machine chamber capacity and at most N batches per machine per day (default 3)."""
	if not doc.get("tx_job_work_type") or not doc.get("planned_start_date"):
		return
	day = frappe.utils.getdate(doc.planned_start_date)
	for op in doc.get("operations") or []:
		ws = op.workstation
		cap, per_day = frappe.db.get_value("Workstation", ws, ["tx_chamber_capacity_kg", "tx_batches_per_day"]) if ws else (0, 0)
		if not cap:
			continue
		if frappe.utils.flt(doc.qty) > cap:
			frappe.throw(_("Batch quantity {0} kg exceeds the chamber capacity of {1} ({2} kg)").format(doc.qty, ws, cap))
		n = frappe.db.sql("""select count(distinct wo.name) from `tabWork Order` wo join `tabWork Order Operation` o on o.parent = wo.name
			where o.workstation = %s and date(wo.planned_start_date) = %s and wo.docstatus < 2 and wo.tx_job_work_type is not null
			and wo.name != %s and wo.status not in ('Stopped', 'Closed') and ifnull(wo.tx_batch_status, '') != 'Reprocessed'""", (ws, day, doc.name or ""))[0][0]
		if (per_day or 3) <= n:
			frappe.throw(_("{0} already has {1} batches on {2}: the daily limit is {3}").format(ws, n, day, per_day or 3))
		break


@frappe.whitelist()
def make_bulk_bom(sample_bom, wastage_pct=0, sales_order=None):
	"""Order confirmed: copy an approved Sample BOM into a Bulk BOM (extra wastage allowance on material lines), linked back to the sample.
	The bulk BOM is left as a draft so the planner can add routing and sub-assembly levels, then submit it and make it the default."""
	s = frappe.get_doc("BOM", sample_bom)
	if s.get("tx_bom_stage") != "Sample":
		frappe.throw(_("{0} is not a Sample BOM").format(sample_bom))
	if s.get("tx_sample_status") != "Approved":
		frappe.throw(_("Sample BOM {0} is not approved yet (status: {1})").format(sample_bom, s.get("tx_sample_status") or "-"))
	b = frappe.copy_doc(s)
	b.update(dict(tx_bom_stage="Bulk", tx_sample_bom=s.name, tx_sample_status=None, is_default=0, is_active=1, docstatus=0, amended_from=None, routing=None))
	b.set("operations", [])
	b.with_operations = 0
	k = 1 + frappe.utils.flt(wastage_pct) / 100
	for r in b.items:
		if frappe.db.get_value("Item", r.item_code, "item_group") != "Trims & Accessories":
			r.qty = frappe.utils.flt(r.qty) * k
	b.insert()
	if sales_order:
		b.add_comment("Comment", _("Bulk BOM made from approved sample {0} on confirmation of {1}").format(s.name, sales_order))
	return b.name
