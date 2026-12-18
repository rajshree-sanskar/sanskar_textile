import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [
	 {
	  "label": "SKU",
	  "fieldname": "item_code",
	  "fieldtype": "Link",
	  "options": "Item",
	  "width": 200
	 },
	 {
	  "label": "Name",
	  "fieldname": "item_name",
	  "fieldtype": "Data",
	  "width": 200
	 },
	 {
	  "label": "Item Group",
	  "fieldname": "item_group",
	  "fieldtype": "Data",
	  "width": 130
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
	if filters.get("item_group"):
		cond, val = " and i.item_group in (select name from `tabItem Group` where lft >= %(lft)s and rgt <= %(rgt)s)", dict(zip(("lft", "rgt"), frappe.db.get_value("Item Group", filters.item_group, ["lft", "rgt"])))
	limit = f" limit {int(filters.limit)}" if filters.get("limit") else ""
	data = frappe.db.sql(f"""
		select soi.item_code, i.item_name, i.item_group, count(distinct so.name) orders, sum(soi.qty) qty, sum(soi.base_net_amount) amount
		from `tabSales Order Item` soi join `tabSales Order` so on so.name = soi.parent and so.docstatus = 1 join `tabItem` i on i.name = soi.item_code
		where 1 = 1 {cond} group by soi.item_code order by amount desc{limit}""", val, as_dict=True)
	return columns, data
