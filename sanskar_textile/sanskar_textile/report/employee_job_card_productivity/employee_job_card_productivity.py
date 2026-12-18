import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [
	 {
	  "label": "Employee",
	  "fieldname": "employee",
	  "fieldtype": "Link",
	  "options": "Employee",
	  "width": 120
	 },
	 {
	  "label": "Name",
	  "fieldname": "employee_name",
	  "fieldtype": "Data",
	  "width": 160
	 },
	 {
	  "label": "Plant",
	  "fieldname": "tx_plant",
	  "fieldtype": "Data",
	  "width": 120
	 },
	 {
	  "label": "Vertical",
	  "fieldname": "tx_vertical",
	  "fieldtype": "Data",
	  "width": 160
	 },
	 {
	  "label": "Designation",
	  "fieldname": "designation",
	  "fieldtype": "Data",
	  "width": 130
	 },
	 {
	  "label": "Job Cards",
	  "fieldname": "job_cards",
	  "fieldtype": "Int",
	  "width": 90
	 },
	 {
	  "label": "Completed Qty",
	  "fieldname": "qty",
	  "fieldtype": "Float",
	  "width": 110
	 },
	 {
	  "label": "Hours",
	  "fieldname": "hours",
	  "fieldtype": "Float",
	  "width": 80
	 },
	 {
	  "label": "Qty / Hour",
	  "fieldname": "qty_per_hour",
	  "fieldtype": "Float",
	  "width": 90
	 }
	]

	cond, val = "", {}
	for f in ("tx_plant", "tx_vertical", "employee"):
		if filters.get(f):
			cond += f" and e.{f} = %({f})s"
			val[f] = filters[f]
	data = frappe.db.sql(f"""
		select e.name employee, e.employee_name, e.tx_plant, e.tx_vertical, e.designation,
			count(distinct jc.name) job_cards, coalesce(sum(tl.completed_qty), 0) qty,
			round(coalesce(sum(tl.time_in_mins), 0) / 60, 1) hours,
			round(coalesce(sum(tl.completed_qty), 0) / nullif(sum(tl.time_in_mins) / 60, 0), 1) qty_per_hour
		from `tabEmployee` e
		left join `tabJob Card Time Log` tl on tl.employee = e.name and tl.parentfield = 'time_logs' and tl.parenttype = 'Job Card'
		left join `tabJob Card` jc on jc.name = tl.parent and jc.docstatus = 1
		where e.status = 'Active' {cond}
		group by e.name order by e.tx_plant, job_cards desc""", val, as_dict=True)
	return columns, data
