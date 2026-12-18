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
	  "label": "Warehouse",
	  "fieldname": "warehouse",
	  "fieldtype": "Link",
	  "options": "Warehouse",
	  "width": 230
	 },
	 {
	  "label": "Item Group",
	  "fieldname": "item_group",
	  "fieldtype": "Data",
	  "width": 150
	 },
	 {
	  "label": "Items",
	  "fieldname": "items",
	  "fieldtype": "Int",
	  "width": 70
	 },
	 {
	  "label": "Qty",
	  "fieldname": "qty",
	  "fieldtype": "Float",
	  "width": 110
	 },
	 {
	  "label": "Stock Value",
	  "fieldname": "value",
	  "fieldtype": "Currency",
	  "width": 130
	 }
	]

	cond, val = "", {}
	if filters.get("tx_plant"):
		cond, val = " and w.tx_plant = %(tx_plant)s", {"tx_plant": filters.tx_plant}
	data = frappe.db.sql(f"""
		select w.tx_plant, bin.warehouse, i.item_group, count(*) items, sum(bin.actual_qty) qty, sum(bin.stock_value) value
		from `tabBin` bin join `tabWarehouse` w on w.name = bin.warehouse join `tabItem` i on i.name = bin.item_code
		where bin.actual_qty > 0 {cond} group by w.tx_plant, bin.warehouse, i.item_group order by w.tx_plant, bin.warehouse, value desc""", val, as_dict=True)
	return columns, data
