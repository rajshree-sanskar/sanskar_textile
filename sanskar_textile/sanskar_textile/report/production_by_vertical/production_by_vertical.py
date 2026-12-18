import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [
	 {
	  "label": "Plant",
	  "fieldname": "tx_plant",
	  "fieldtype": "Data",
	  "width": 90
	 },
	 {
	  "label": "Vertical",
	  "fieldname": "tx_vertical",
	  "fieldtype": "Data",
	  "width": 200
	 },
	 {
	  "label": "Work Orders",
	  "fieldname": "work_orders",
	  "fieldtype": "Int",
	  "width": 100
	 },
	 {
	  "label": "Completed",
	  "fieldname": "completed",
	  "fieldtype": "Int",
	  "width": 90
	 },
	 {
	  "label": "Qty to Produce",
	  "fieldname": "qty",
	  "fieldtype": "Float",
	  "width": 120
	 },
	 {
	  "label": "Qty Produced",
	  "fieldname": "produced_qty",
	  "fieldtype": "Float",
	  "width": 120
	 },
	 {
	  "label": "Job Cards",
	  "fieldname": "job_cards",
	  "fieldtype": "Int",
	  "width": 90
	 },
	 {
	  "label": "Machine Hours",
	  "fieldname": "hours",
	  "fieldtype": "Float",
	  "width": 110
	 }
	]

	cond, val = "", {}
	if filters.get("tx_plant"):
		cond, val = " and wo.tx_plant = %(tx_plant)s", {"tx_plant": filters.tx_plant}
	data = frappe.db.sql(f"""
		select wo.tx_plant, wo.tx_vertical, count(*) work_orders, sum(wo.status = 'Completed') completed, sum(wo.qty) qty,
			sum(wo.produced_qty) produced_qty, coalesce(sum(j.cnt), 0) job_cards, round(coalesce(sum(j.mins), 0) / 60, 1) hours
		from `tabWork Order` wo left join (select work_order, count(*) cnt, sum(total_time_in_mins) mins from `tabJob Card`
			where docstatus = 1 group by work_order) j on j.work_order = wo.name
		where wo.docstatus = 1 {cond} group by wo.tx_plant, wo.tx_vertical order by wo.tx_plant, work_orders desc""", val, as_dict=True)
	return columns, data
