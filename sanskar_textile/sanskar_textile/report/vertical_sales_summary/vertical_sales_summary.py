import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [
	 {
	  "label": "Vertical",
	  "fieldname": "tx_vertical",
	  "fieldtype": "Data",
	  "width": 200
	 },
	 {
	  "label": "Orders",
	  "fieldname": "orders",
	  "fieldtype": "Int",
	  "width": 80
	 },
	 {
	  "label": "Customers",
	  "fieldname": "customers",
	  "fieldtype": "Int",
	  "width": 90
	 },
	 {
	  "label": "Qty",
	  "fieldname": "qty",
	  "fieldtype": "Float",
	  "width": 90
	 },
	 {
	  "label": "Order Value",
	  "fieldname": "amount",
	  "fieldtype": "Currency",
	  "width": 130
	 },
	 {
	  "label": "% Delivered",
	  "fieldname": "per_delivered",
	  "fieldtype": "Percent",
	  "width": 100
	 },
	 {
	  "label": "% Billed",
	  "fieldname": "per_billed",
	  "fieldtype": "Percent",
	  "width": 100
	 }
	]

	cond, val = "", {}
	if filters.get("from_date"):
		cond += " and transaction_date >= %(from_date)s"
		val["from_date"] = filters.from_date
	if filters.get("to_date"):
		cond += " and transaction_date <= %(to_date)s"
		val["to_date"] = filters.to_date
	data = frappe.db.sql(f"""
		select coalesce(nullif(tx_vertical, ''), 'Unassigned') tx_vertical, count(*) orders, count(distinct customer) customers, sum(total_qty) qty,
			sum(grand_total) amount, round(avg(per_delivered), 1) per_delivered, round(avg(per_billed), 1) per_billed
		from `tabSales Order` where docstatus = 1 {cond} group by tx_vertical order by amount desc""", val, as_dict=True)
	return columns, data
