import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [
	 {
	  "label": "Workstation",
	  "fieldname": "workstation",
	  "fieldtype": "Link",
	  "options": "Workstation",
	  "width": 240
	 },
	 {
	  "label": "Plant",
	  "fieldname": "tx_plant",
	  "fieldtype": "Data",
	  "width": 80
	 },
	 {
	  "label": "Vertical",
	  "fieldname": "tx_vertical",
	  "fieldtype": "Data",
	  "width": 170
	 },
	 {
	  "label": "Job Cards",
	  "fieldname": "job_cards",
	  "fieldtype": "Int",
	  "width": 90
	 },
	 {
	  "label": "Hours",
	  "fieldname": "hours",
	  "fieldtype": "Float",
	  "width": 80
	 },
	 {
	  "label": "Qty",
	  "fieldname": "qty",
	  "fieldtype": "Float",
	  "width": 90
	 },
	 {
	  "label": "Operators",
	  "fieldname": "operators",
	  "fieldtype": "Int",
	  "width": 80
	 }
	]

	cond, val = "", {}
	if filters.get("tx_plant"):
		cond, val = " and w.tx_plant = %(tx_plant)s", {"tx_plant": filters.tx_plant}
	limit = f" limit {int(filters.limit)}" if filters.get("limit") else ""
	data = frappe.db.sql(f"""
		select jc.workstation, w.tx_plant, w.tx_vertical, count(distinct jc.name) job_cards, round(coalesce(sum(tl.time_in_mins), 0) / 60, 1) hours,
			coalesce(sum(tl.completed_qty), 0) qty, count(distinct tl.employee) operators
		from `tabJob Card` jc join `tabWorkstation` w on w.name = jc.workstation
		left join `tabJob Card Time Log` tl on tl.parent = jc.name and tl.parentfield = 'time_logs'
		where jc.docstatus = 1 {cond} group by jc.workstation order by hours desc{limit}""", val, as_dict=True)
	return columns, data
