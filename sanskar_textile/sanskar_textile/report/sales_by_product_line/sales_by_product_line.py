import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [
	 {
	  "label": "Product Line",
	  "fieldname": "item_group",
	  "fieldtype": "Data",
	  "width": 170
	 },
	 {
	  "label": "SKUs",
	  "fieldname": "skus",
	  "fieldtype": "Int",
	  "width": 70
	 },
	 {
	  "label": "Orders",
	  "fieldname": "orders",
	  "fieldtype": "Int",
	  "width": 80
	 },
	 {
	  "label": "Qty",
	  "fieldname": "qty",
	  "fieldtype": "Float",
	  "width": 90
	 },
	 {
	  "label": "Amount",
	  "fieldname": "amount",
	  "fieldtype": "Currency",
	  "width": 130
	 }
	]

	cond, val = "", {}
	if filters.get("from_date"):
		cond += " and so.transaction_date >= %(from_date)s"; val["from_date"] = filters.from_date
	if filters.get("to_date"):
		cond += " and so.transaction_date <= %(to_date)s"; val["to_date"] = filters.to_date
	data = frappe.db.sql(f"""
		select i.item_group, count(distinct soi.item_code) skus, count(distinct so.name) orders, sum(soi.qty) qty, sum(soi.base_net_amount) amount
		from `tabSales Order Item` soi join `tabSales Order` so on so.name = soi.parent and so.docstatus = 1 join `tabItem` i on i.name = soi.item_code
		where 1 = 1 {cond} group by i.item_group order by amount desc""", val, as_dict=True)
	return columns, data
