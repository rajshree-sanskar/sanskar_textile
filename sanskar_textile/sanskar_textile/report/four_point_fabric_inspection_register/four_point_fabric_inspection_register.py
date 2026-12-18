import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [
	 {
	  "label": "Inspection",
	  "fieldname": "name",
	  "fieldtype": "Link",
	  "options": "Four-Point Fabric Inspection",
	  "width": 130
	 },
	 {
	  "label": "Date",
	  "fieldname": "inspection_date",
	  "fieldtype": "Date",
	  "width": 95
	 },
	 {
	  "label": "Type",
	  "fieldname": "inspection_type",
	  "fieldtype": "Data",
	  "width": 110
	 },
	 {
	  "label": "Item",
	  "fieldname": "item_code",
	  "fieldtype": "Link",
	  "options": "Item",
	  "width": 200
	 },
	 {
	  "label": "Roll / Batch",
	  "fieldname": "batch_no",
	  "fieldtype": "Link",
	  "options": "Batch",
	  "width": 130
	 },
	 {
	  "label": "Work Order",
	  "fieldname": "work_order",
	  "fieldtype": "Link",
	  "options": "Work Order",
	  "width": 130
	 },
	 {
	  "label": "Stock Entry",
	  "fieldname": "stock_entry",
	  "fieldtype": "Link",
	  "options": "Stock Entry",
	  "width": 120
	 },
	 {
	  "label": "Purchase Receipt",
	  "fieldname": "purchase_receipt",
	  "fieldtype": "Link",
	  "options": "Purchase Receipt",
	  "width": 130
	 },
	 {
	  "label": "Length (yd)",
	  "fieldname": "length_yards",
	  "fieldtype": "Float",
	  "width": 90
	 },
	 {
	  "label": "Points",
	  "fieldname": "total_points",
	  "fieldtype": "Float",
	  "width": 70
	 },
	 {
	  "label": "Pts / 100 sq yd",
	  "fieldname": "points_per_100_sqyd",
	  "fieldtype": "Float",
	  "width": 110
	 },
	 {
	  "label": "Result",
	  "fieldname": "result",
	  "fieldtype": "Data",
	  "width": 70
	 },
	 {
	  "label": "Batch QC Status",
	  "fieldname": "qc_status",
	  "fieldtype": "Data",
	  "width": 110
	 },
	 {
	  "label": "Doc Status",
	  "fieldname": "doc_status",
	  "fieldtype": "Data",
	  "width": 90
	 }
	]

	cond, val = "", {}
	for f in ("inspection_type", "result", "work_order"):
		if filters.get(f):
			cond += f" and fi.{f} = %({f})s"
			val[f] = filters[f]
	if filters.get("from_date"):
		cond += " and fi.inspection_date >= %(from_date)s"
		val["from_date"] = filters.from_date
	if filters.get("to_date"):
		cond += " and fi.inspection_date <= %(to_date)s"
		val["to_date"] = filters.to_date
	data = frappe.db.sql(f"""
		select fi.name, fi.inspection_date, fi.inspection_type, fi.item_code, fi.batch_no, fi.work_order, fi.stock_entry, fi.purchase_receipt,
			fi.length_yards, fi.total_points, fi.points_per_100_sqyd, fi.result, b.tx_qc_status qc_status,
			case fi.docstatus when 0 then 'Draft' when 1 then 'Submitted' else 'Cancelled' end doc_status
		from `tabFour-Point Fabric Inspection` fi left join `tabBatch` b on b.name = fi.batch_no
		where fi.docstatus < 2 {cond} order by fi.inspection_date desc, fi.name desc""", val, as_dict=True)
	return columns, data
