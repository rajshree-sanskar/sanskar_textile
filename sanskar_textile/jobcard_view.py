"""Readable, colour-coded Job Cards for the Calendar and Gantt views.
Gantt reads subject / color / progress from the Job Card itself; Calendar gets its events from get_job_details (overridden below)."""
import frappe
from frappe.utils import flt

STAGE_COLORS = {
	"Spinning": "#8E7CC3", "Weaving": "#4F8EF7", "Knitting": "#2BB3A3", "Dyeing": "#E8664F",
	"Decoration": "#E7A53B", "Cutting & Stitching": "#4CAF72", "Finishing & Packing": "#7A8B99",
}
DEFAULT_COLOR = "#89bcde"


def _context(jc):
	wo = frappe.db.get_value("Work Order", jc.work_order, ["production_item", "item_name", "tx_stage", "tx_plant"], as_dict=True) or frappe._dict()
	emp = frappe.db.get_value("Job Card Time Log", {"parent": jc.name, "employee": ["is", "set"]}, "employee") if jc.name else None
	return wo, (frappe.db.get_value("Employee", emp, "employee_name") if emp else None)


def describe(jc):
	"""subject / colour / progress for one Job Card (doc or dict)."""
	wo, emp = _context(jc)
	station = (jc.workstation or "").split()[-1] if jc.workstation else ""
	subject = f"{jc.operation} · {wo.get('item_name') or jc.production_item or ''} · {station}".strip(" ·")
	if emp:
		subject += f" · {emp.split()[0]}"
	done = flt(jc.total_completed_qty) / flt(jc.for_quantity) * 100 if flt(jc.for_quantity) else 0
	return {"subject": subject[:140], "color": STAGE_COLORS.get(wo.get("tx_stage"), DEFAULT_COLOR), "progress": round(min(done, 100))}


def set_view_fields(doc, method=None):
	doc.update(describe(doc))


def backfill():
	"""Fill the three fields on every existing Job Card (direct write: submitted documents cannot be edited)."""
	n = 0
	for name in frappe.get_all("Job Card", pluck="name"):
		jc = frappe.get_doc("Job Card", name)
		frappe.db.set_value("Job Card", name, describe(jc), update_modified=False); n += 1
	print(f"job cards updated: {n}")


@frappe.whitelist()
def get_job_details(start: str, end: str, filters: str | None = None):
	"""Calendar events: title = operation / item / workstation / operator, coloured by process stage; only cards inside the visible range."""
	from frappe.desk.reportview import get_filters_cond, get_match_cond

	conditions = get_filters_cond("Job Card", filters, []) + get_match_cond("Job Card")
	rows = frappe.db.sql(
		f"""select jc.name, jc.work_order, jc.operation, jc.workstation, jc.status, jc.for_quantity, jc.total_completed_qty,
			wo.item_name, wo.tx_stage, min(tl.from_time) from_time, max(tl.to_time) to_time,
			(select e.employee_name from `tabEmployee` e where e.name = min(tl.employee)) employee_name
		from `tabJob Card` jc join `tabJob Card Time Log` tl on tl.parent = jc.name left join `tabWork Order` wo on wo.name = jc.work_order
		where jc.docstatus < 2 {conditions} group by jc.name having to_time >= %(start)s and from_time <= %(end)s""",
		{"start": start, "end": end}, as_dict=True)
	events = []
	for d in rows:
		station = (d.workstation or "").split()[-1]
		lines = [f"{d.operation} · {d.item_name or ''}", f"{station} · {d.employee_name or 'unassigned'} · {int(flt(d.total_completed_qty))}/{int(flt(d.for_quantity))}"]
		events.append({"from_time": d.from_time, "to_time": d.to_time, "name": d.name, "subject": "\n".join(lines),
			"color": STAGE_COLORS.get(d.tx_stage, DEFAULT_COLOR)})
	return events
