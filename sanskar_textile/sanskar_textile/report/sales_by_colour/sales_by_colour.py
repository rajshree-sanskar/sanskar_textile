import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [
	 {
	  "label": "Colour",
	  "fieldname": "colour",
	  "fieldtype": "Data",
	  "width": 160
	 },
	 {
	  "label": "SKUs",
	  "fieldname": "skus",
	  "fieldtype": "Int",
	  "width": 70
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
	if filters.get("item_group"):
		cond += " and soi.item_code in (select i.name from `tabItem` i join `tabItem Group` g on g.name = i.item_group where g.lft >= %(lft)s and g.rgt <= %(rgt)s)"
		val.update(zip(("lft", "rgt"), frappe.db.get_value("Item Group", filters.item_group, ["lft", "rgt"])))
	data = frappe.db.sql(f"""
		select coalesce(a.attribute_value, 'Style / no colour variant') colour, count(distinct soi.item_code) skus, sum(soi.qty) qty, sum(soi.base_net_amount) amount
		from `tabSales Order Item` soi join `tabSales Order` so on so.name = soi.parent and so.docstatus = 1
		left join `tabItem Variant Attribute` a on a.parent = soi.item_code and a.attribute = 'Colour'
		where 1 = 1 {cond} group by colour order by amount desc""", val, as_dict=True)
	return columns, data
