import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [{'label': 'Job Work Order', 'fieldname': 'name', 'fieldtype': 'Link', 'width': 150, 'options': 'Subcontracting Inward Order'}, {'label': 'Customer', 'fieldname': 'customer', 'fieldtype': 'Link', 'width': 190, 'options': 'Customer'}, {'label': 'Service', 'fieldname': 'service', 'fieldtype': 'Data', 'width': 190}, {'label': 'Status', 'fieldname': 'status', 'fieldtype': 'Data', 'width': 90}, {'label': 'Received (kg)', 'fieldname': 'received', 'fieldtype': 'Float', 'width': 95}, {'label': 'Consumed (kg)', 'fieldname': 'consumed', 'fieldtype': 'Float', 'width': 95}, {'label': 'Produced (kg)', 'fieldname': 'produced', 'fieldtype': 'Float', 'width': 95}, {'label': 'Process Loss (kg)', 'fieldname': 'loss', 'fieldtype': 'Float', 'width': 110}, {'label': 'Loss %', 'fieldname': 'loss_pct', 'fieldtype': 'Percent', 'width': 70}, {'label': 'Delivered (kg)', 'fieldname': 'delivered', 'fieldtype': 'Float', 'width': 95}, {'label': 'Pending With Us (kg)', 'fieldname': 'pending', 'fieldtype': 'Float', 'width': 120}, {'label': 'Billed (Rs)', 'fieldname': 'billed', 'fieldtype': 'Currency', 'width': 110}, {'label': 'Sales Order', 'fieldname': 'sales_order', 'fieldtype': 'Link', 'width': 130, 'options': 'Sales Order'}]
	cond, val = "", {}
	if filters.get("customer"): cond += " and s.customer = %(customer)s"; val["customer"] = filters.customer
	if filters.get("from_date"): cond += " and s.transaction_date >= %(from_date)s"; val["from_date"] = filters.from_date
	if filters.get("to_date"): cond += " and s.transaction_date <= %(to_date)s"; val["to_date"] = filters.to_date
	rows = frappe.db.sql(f"""
		select s.name, s.customer, s.status, s.sales_order,
			(select group_concat(distinct i.item_name separator ', ') from `tabSubcontracting Inward Order Service Item` i where i.parent = s.name) service,
			(select ifnull(sum(r.received_qty), 0) from `tabSubcontracting Inward Order Received Item` r where r.parent = s.name and r.is_customer_provided_item = 1) received,
			(select ifnull(sum(r.consumed_qty), 0) from `tabSubcontracting Inward Order Received Item` r where r.parent = s.name and r.is_customer_provided_item = 1) consumed,
			(select ifnull(sum(i.produced_qty), 0) from `tabSubcontracting Inward Order Item` i where i.parent = s.name) produced,
			(select ifnull(sum(i.process_loss_qty), 0) from `tabSubcontracting Inward Order Item` i where i.parent = s.name) loss,
			(select ifnull(sum(i.delivered_qty), 0) from `tabSubcontracting Inward Order Item` i where i.parent = s.name) delivered,
			(select ifnull(sum(si.grand_total), 0) from `tabSales Invoice` si where si.docstatus = 1 and exists (select 1 from `tabSales Invoice Item` sii where sii.parent = si.name and sii.sales_order = s.sales_order)) billed
		from `tabSubcontracting Inward Order` s where s.docstatus = 1 {cond} order by s.creation""", val, as_dict=True)
	for r in rows:
		r["loss_pct"] = round(r.loss * 100 / r.produced, 2) if r.produced else 0
		r["pending"] = round(r.produced - r.delivered, 3)
	return columns, rows
