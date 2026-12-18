import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [{'label': 'Batch (WO)', 'fieldname': 'name', 'fieldtype': 'Link', 'width': 130, 'options': 'Work Order'}, {'label': 'Type', 'fieldname': 'job_work_type', 'fieldtype': 'Data', 'width': 110}, {'label': 'Customer / Unit', 'fieldname': 'party', 'fieldtype': 'Data', 'width': 170}, {'label': 'Fabric', 'fieldname': 'production_item', 'fieldtype': 'Link', 'width': 190, 'options': 'Item'}, {'label': 'Qty (kg)', 'fieldname': 'qty', 'fieldtype': 'Float', 'width': 80}, {'label': 'Machine', 'fieldname': 'machine', 'fieldtype': 'Link', 'width': 140, 'options': 'Workstation'}, {'label': 'Planned Start', 'fieldname': 'planned_start_date', 'fieldtype': 'Datetime', 'width': 140}, {'label': 'Planned End', 'fieldname': 'planned_end_date', 'fieldtype': 'Datetime', 'width': 140}, {'label': 'Batches That Day On Machine', 'fieldname': 'day_load', 'fieldtype': 'Int', 'width': 110}, {'label': 'Batch Status', 'fieldname': 'tx_batch_status', 'fieldtype': 'Data', 'width': 110}, {'label': 'Pre-setting', 'fieldname': 'tx_presetting', 'fieldtype': 'Check', 'width': 70}, {'label': 'QA', 'fieldname': 'tx_qa_required', 'fieldtype': 'Check', 'width': 50}, {'label': 'FOB', 'fieldname': 'tx_fob_status', 'fieldtype': 'Data', 'width': 100}, {'label': 'Faulty Reviews', 'fieldname': 'faulty', 'fieldtype': 'Int', 'width': 80}, {'label': 'Reprocess Of', 'fieldname': 'tx_reprocess_of', 'fieldtype': 'Link', 'width': 130, 'options': 'Work Order'}, {'label': 'Fast-moving', 'fieldname': 'tx_fast_moving', 'fieldtype': 'Check', 'width': 80}, {'label': 'Produced', 'fieldname': 'produced_qty', 'fieldtype': 'Float', 'width': 80}, {'label': 'Status', 'fieldname': 'status', 'fieldtype': 'Data', 'width': 110}]
	cond, val = "", {}
	if filters.get("job_work_type"): cond += " and wo.tx_job_work_type = %(job_work_type)s"; val["job_work_type"] = filters.job_work_type
	if filters.get("batch_status"): cond += " and wo.tx_batch_status = %(batch_status)s"; val["batch_status"] = filters.batch_status
	if filters.get("from_date"): cond += " and date(wo.planned_start_date) >= %(from_date)s"; val["from_date"] = filters.from_date
	if filters.get("to_date"): cond += " and date(wo.planned_start_date) <= %(to_date)s"; val["to_date"] = filters.to_date
	if filters.get("machine"): cond += " and m.workstation = %(machine)s"; val["machine"] = filters.machine
	data = frappe.db.sql(f"""
		select wo.name, wo.tx_job_work_type job_work_type, coalesce(sio.customer, 'Own unit (internal)') party, wo.production_item, wo.qty, m.workstation machine,
			wo.planned_start_date, wo.planned_end_date, wo.tx_batch_status, wo.tx_presetting, wo.tx_qa_required, wo.tx_fob_status, wo.tx_reprocess_of, wo.tx_fast_moving, wo.produced_qty, wo.status,
			(select count(*) from `tabNon Conformance` f where f.tx_work_order = wo.name) faulty,
			(select count(distinct w2.name) from `tabWork Order` w2 join `tabWork Order Operation` o2 on o2.parent = w2.name where o2.workstation = m.workstation
				and date(w2.planned_start_date) = date(wo.planned_start_date) and w2.docstatus = 1 and w2.tx_job_work_type is not null and ifnull(w2.tx_batch_status, '') != 'Reprocessed') day_load
		from `tabWork Order` wo
		left join `tabSubcontracting Inward Order` sio on sio.name = wo.subcontracting_inward_order
		left join (select parent, min(workstation) workstation from `tabWork Order Operation` where operation in ('Fabric Dyeing', 'Warp Knitting') group by parent) m on m.parent = wo.name
		where wo.docstatus = 1 and wo.tx_vertical = 'Fabric Dyeing' and wo.tx_job_work_type is not null and wo.tx_job_work_type != '' {cond} order by wo.planned_start_date, wo.name""", val, as_dict=True)
	return columns, data
