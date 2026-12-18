import frappe
from frappe import _


def execute(filters=None):
	filters = frappe._dict(filters or {})
	columns = [{'label': 'Beam (Batch)', 'fieldname': 'beam', 'fieldtype': 'Link', 'width': 120, 'options': 'Batch'}, {'label': 'Beam Item', 'fieldname': 'item', 'fieldtype': 'Link', 'width': 170, 'options': 'Item'}, {'label': 'Owner', 'fieldname': 'ownership', 'fieldtype': 'Data', 'width': 110}, {'label': 'Customer', 'fieldname': 'customer', 'fieldtype': 'Link', 'width': 150, 'options': 'Customer'}, {'label': 'Weight (kg)', 'fieldname': 'weight', 'fieldtype': 'Float', 'width': 90}, {'label': 'Length (m)', 'fieldname': 'length_m', 'fieldtype': 'Float', 'width': 90}, {'label': 'Ends', 'fieldname': 'ends', 'fieldtype': 'Int', 'width': 70}, {'label': 'Warping', 'fieldname': 'route', 'fieldtype': 'Data', 'width': 110}, {'label': 'Status', 'fieldname': 'status', 'fieldtype': 'Data', 'width': 110}, {'label': 'Beam Set', 'fieldname': 'beam_set', 'fieldtype': 'Data', 'width': 110}, {'label': 'Issued To Knitting (kg)', 'fieldname': 'issued', 'fieldtype': 'Float', 'width': 120}, {'label': 'Residual (kg)', 'fieldname': 'residual', 'fieldtype': 'Float', 'width': 90}, {'label': 'Reused', 'fieldname': 'reuse', 'fieldtype': 'Int', 'width': 70}, {'label': 'Knitting WO', 'fieldname': 'knit_wo', 'fieldtype': 'Data', 'width': 190}, {'label': 'Machine', 'fieldname': 'machine', 'fieldtype': 'Data', 'width': 160}, {'label': 'Rolls Made', 'fieldname': 'rolls', 'fieldtype': 'Int', 'width': 80}]
	cond, val = "", {}
	if filters.get("ownership"): cond += " and b.tx_ownership = %(ownership)s"; val["ownership"] = filters.ownership
	if filters.get("status"): cond += " and b.tx_beam_status = %(status)s"; val["status"] = filters.status
	beams = frappe.db.sql(f"""select b.name beam, b.item, b.tx_ownership ownership, b.tx_customer customer, b.tx_beam_length_m length_m, b.tx_beam_ends ends, b.tx_beam_route route,
		b.tx_beam_status status, b.tx_beam_set beam_set, b.tx_beam_reuse reuse from `tabBatch` b where ifnull(b.tx_beam_status, '') != '' {cond} order by b.creation""", val, as_dict=True)
	out = []
	for b in beams:
		ent = frappe.db.sql("""select e.qty, sb.voucher_type, sb.voucher_no, se.purpose, se.work_order from `tabSerial and Batch Entry` e join `tabSerial and Batch Bundle` sb on sb.name = e.parent
			left join `tabStock Entry` se on se.name = sb.voucher_no and sb.voucher_type = 'Stock Entry'
			where e.batch_no = %s and sb.docstatus = 1 and sb.is_cancelled = 0""", b.beam, as_dict=True)
		b["weight"] = sum(e.qty for e in ent if e.qty > 0 and (e.purpose == "Manufacture" or e.voucher_type == "Subcontracting Receipt"))
		b["residual"] = round(sum(e.qty for e in ent if e.purpose != "Subcontracting Delivery") if False else sum(e.qty for e in ent), 3)
		issued = [e for e in ent if e.qty < 0 and e.purpose == "Material Transfer for Manufacture"]
		b["issued"] = abs(sum(e.qty for e in issued))
		wos = sorted({e.work_order for e in issued if e.work_order})
		b["knit_wo"] = ", ".join(wos)
		b["machine"] = frappe.db.get_value("Work Order Operation", {"parent": wos[0], "operation": "Warp Knitting"}, "workstation") if wos else None
		b["rolls"] = frappe.db.sql("""select count(distinct e.batch_no) from `tabSerial and Batch Entry` e join `tabSerial and Batch Bundle` sb on sb.name = e.parent join `tabStock Entry` se on se.name = sb.voucher_no
			where sb.voucher_type = 'Stock Entry' and se.purpose = 'Manufacture' and se.work_order in %s and e.qty > 0""", (tuple(wos),))[0][0] if wos else 0
		if not filters.get("machine") or b["machine"] == filters.machine: out.append(b)
	return columns, out
