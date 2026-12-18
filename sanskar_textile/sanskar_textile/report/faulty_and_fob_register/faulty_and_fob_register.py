import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [{'label': 'Non Conformance', 'fieldname': 'name', 'fieldtype': 'Link', 'width': 110, 'options': 'Non Conformance'}, {'label': 'Batch (WO)', 'fieldname': 'tx_work_order', 'fieldtype': 'Link', 'width': 130, 'options': 'Work Order'}, {'label': 'Gate', 'fieldname': 'tx_gate', 'fieldtype': 'Link', 'width': 150, 'options': 'Operation'}, {'label': 'Raised From', 'fieldname': 'tx_source', 'fieldtype': 'Data', 'width': 110}, {'label': 'Result', 'fieldname': 'tx_decision', 'fieldtype': 'Data', 'width': 90}, {'label': 'Resume At', 'fieldname': 'tx_resume_gate', 'fieldtype': 'Data', 'width': 110}, {'label': 'Reprocess Batch', 'fieldname': 'tx_new_work_order', 'fieldtype': 'Link', 'width': 130, 'options': 'Work Order'}, {'label': 'Fault', 'fieldname': 'details', 'fieldtype': 'Data', 'width': 300}, {'label': 'Batch Status', 'fieldname': 'tx_batch_status', 'fieldtype': 'Data', 'width': 100}, {'label': 'FOB', 'fieldname': 'tx_fob_status', 'fieldtype': 'Data', 'width': 100}, {'label': 'Fast-moving', 'fieldname': 'tx_fast_moving', 'fieldtype': 'Check', 'width': 80}]
	cond, val = "", {}
	for f, col in (("decision", "tx_decision"), ("source", "tx_source")):
		if filters.get(f): cond += f" and n.{col} = %({f})s"; val[f] = filters[f]
	if filters.get("from_date"): cond += " and date(n.creation) >= %(from_date)s"; val["from_date"] = filters.from_date
	if filters.get("to_date"): cond += " and date(n.creation) <= %(to_date)s"; val["to_date"] = filters.to_date
	rows = frappe.db.sql(f"""select n.name, n.tx_work_order, n.tx_gate, n.tx_source, n.tx_decision, n.tx_resume_gate, n.tx_new_work_order, n.details, wo.tx_batch_status, wo.tx_fob_status, wo.tx_fast_moving
		from `tabNon Conformance` n left join `tabWork Order` wo on wo.name = n.tx_work_order where n.docstatus < 2 and ifnull(n.tx_work_order, '') != '' {cond} order by n.creation desc""", val, as_dict=True)
	if not filters.get("decision") and not filters.get("source"):       # FOB approvals sit beside the faulty reviews
		rows += frappe.db.sql("""select concat('FOB ', wo.name) name, wo.name tx_work_order, 'Folding & Packing' tx_gate, 'FOB gate' tx_source, wo.tx_fob_status tx_decision, null tx_resume_gate, null tx_new_work_order,
			'Customer FOB approval at packing' details, wo.tx_batch_status, wo.tx_fob_status, wo.tx_fast_moving from `tabWork Order` wo where wo.docstatus = 1 and wo.tx_fob_required = 1""", as_dict=True)
	return columns, rows
