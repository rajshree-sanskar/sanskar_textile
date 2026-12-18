import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [
	 {
	  "label": "Roll / Batch",
	  "fieldname": "name",
	  "fieldtype": "Link",
	  "options": "Batch",
	  "width": 140
	 },
	 {
	  "label": "Item",
	  "fieldname": "item",
	  "fieldtype": "Link",
	  "options": "Item",
	  "width": 210
	 },
	 {
	  "label": "Stock Entry",
	  "fieldname": "stock_entry",
	  "fieldtype": "Link",
	  "options": "Stock Entry",
	  "width": 120
	 },
	 {
	  "label": "Inspection",
	  "fieldname": "inspection",
	  "fieldtype": "Link",
	  "options": "Four-Point Fabric Inspection",
	  "width": 130
	 },
	 {
	  "label": "Result",
	  "fieldname": "result",
	  "fieldtype": "Data",
	  "width": 70
	 },
	 {
	  "label": "QC Status",
	  "fieldname": "tx_qc_status",
	  "fieldtype": "Data",
	  "width": 90
	 },
	 {
	  "label": "Qty on Hand",
	  "fieldname": "qty_on_hand",
	  "fieldtype": "Float",
	  "width": 100
	 }
	]

	cond, val = "", {}
	if filters.get("item"):
		cond, val = " and b.item = %(item)s", {"item": filters.item}
	data = frappe.db.sql(f"""
		select b.name, b.item, wo.tx_plant, wo.tx_vertical, wo.name work_order, b.reference_name stock_entry, fi.name inspection, fi.result, b.tx_qc_status,
			(select coalesce(sum(sle.actual_qty), 0) from `tabStock Ledger Entry` sle where sle.batch_no = b.name and sle.is_cancelled = 0) qty_on_hand
		from `tabBatch` b
		left join `tabStock Entry` se on se.name = b.reference_name and b.reference_doctype = 'Stock Entry'
		left join `tabWork Order` wo on wo.name = se.work_order
		left join `tabFour-Point Fabric Inspection` fi on fi.batch_no = b.name and fi.docstatus = 1
		where b.item in (select name from `tabItem` where item_group like '%%Fabric') {cond}
		order by b.creation""", val, as_dict=True)
	return columns, data
