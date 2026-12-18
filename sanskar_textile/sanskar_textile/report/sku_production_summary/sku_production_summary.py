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
	  "hidden": 1,
	  "width": 200
	 },
	 {
	  "label": "Item Group",
	  "fieldname": "item_group",
	  "fieldtype": "Data",
	  "width": 130
	 },
	 {
	  "label": "Plant",
	  "fieldname": "tx_plant",
	  "fieldtype": "Data",
	  "width": 80
	 },
	 {
	  "label": "Work Orders",
	  "fieldname": "work_orders",
	  "fieldtype": "Int",
	  "width": 100
	 },
	 {
	  "label": "Qty Produced",
	  "fieldname": "produced_qty",
	  "fieldtype": "Float",
	  "width": 110
	 },
	 {
	  "label": "Machine Hours",
	  "fieldname": "hours",
	  "fieldtype": "Float",
	  "width": 110
	 }
	]

	cond, val = "", {}
	if filters.get("item_group"):
		cond, val = " and i.item_group in (select name from `tabItem Group` where lft >= %(lft)s and rgt <= %(rgt)s)", dict(zip(("lft", "rgt"), frappe.db.get_value("Item Group", filters.item_group, ["lft", "rgt"])))
	limit = f" limit {int(filters.limit)}" if filters.get("limit") else ""
	data = frappe.db.sql(f"""
		select wo.production_item item_code, i.item_name, i.item_group, max(wo.tx_plant) tx_plant, count(*) work_orders, sum(wo.produced_qty) produced_qty,
			round(coalesce(sum(j.mins), 0) / 60, 1) hours
		from `tabWork Order` wo join `tabItem` i on i.name = wo.production_item
		left join (select work_order, sum(total_time_in_mins) mins from `tabJob Card` where docstatus = 1 group by work_order) j on j.work_order = wo.name
		where wo.docstatus = 1 {cond} group by wo.production_item order by produced_qty desc{limit}""", val, as_dict=True)
	return columns, data
