"""Links Four-Point Fabric Inspection to the transactions that produce or receive the roll.

- create_drafts(): draft inspections for the batches of a Stock Entry (Manufacture),
  Work Order or Purchase Receipt. Idempotent: a batch with an open or submitted inspection is skipped.
- on_manufacture / on_receipt: doc_events that call create_drafts automatically for fabric items.
"""
import frappe
from frappe import _

YD_PER_KG = 4.2  # estimate only, same factor as the demo data; the inspector enters the measured length
FALLBACK_WIDTH = 58


def is_fabric(item_code):
	return (frappe.get_cached_value("Item", item_code, "item_group") or "").endswith("Fabric")


def _batches(row):
	if row.get("batch_no"):
		return [(row.batch_no, row.qty)]
	if row.get("serial_and_batch_bundle"):
		rows = frappe.get_all("Serial and Batch Entry", {"parent": row.serial_and_batch_bundle, "batch_no": ["is", "set"]},
			["batch_no", "qty"])
		return [(r.batch_no, abs(r.qty)) for r in rows]
	return []


def _draft(item, batch, qty, **link):
	if frappe.db.exists("Four-Point Fabric Inspection", {"batch_no": batch, "docstatus": ["<", 2]}):
		return None
	it = frappe.get_cached_doc("Item", item)
	fi = frappe.get_doc({
		"doctype": "Four-Point Fabric Inspection", "inspection_type": "Finished Fabric" if item.startswith("Dyed") else "Incoming",
		"inspection_date": frappe.utils.today(), "company": frappe.defaults.get_global_default("company"),
		"item_code": item, "batch_no": batch, "length_yards": round((qty or 0) * YD_PER_KG, 1),
		"width_inch": it.tx_fabric_width or FALLBACK_WIDTH, "gsm_actual": it.tx_gsm, **link,
	})
	fi.insert(ignore_permissions=True)
	return fi.name


def _from_stock_entry(se):
	out = []
	for r in se.items:
		if r.t_warehouse and not r.s_warehouse and is_fabric(r.item_code):
			for batch, qty in _batches(r):
				n = _draft(r.item_code, batch, qty, stock_entry=se.name, work_order=se.work_order)
				if n: out.append(n)
	return out


def _from_purchase_receipt(pr):
	out = []
	for r in pr.items:
		if is_fabric(r.item_code):
			for batch, qty in _batches(r):
				n = _draft(r.item_code, batch, qty, purchase_receipt=pr.name, supplier=pr.supplier)
				if n: out.append(n)
	return out


@frappe.whitelist()
def create_drafts(doctype, name):
	doc = frappe.get_doc(doctype, name)
	if doc.docstatus != 1:
		frappe.throw(_("Submit {0} first.").format(name))
	if doctype == "Work Order":
		names = []
		for se in frappe.get_all("Stock Entry", {"work_order": name, "purpose": "Manufacture", "docstatus": 1}, pluck="name"):
			names += _from_stock_entry(frappe.get_doc("Stock Entry", se))
	elif doctype == "Stock Entry":
		names = _from_stock_entry(doc)
	elif doctype == "Purchase Receipt":
		names = _from_purchase_receipt(doc)
	else:
		frappe.throw(_("Unsupported document type"))
	field = {"Work Order": "work_order", "Stock Entry": "stock_entry", "Purchase Receipt": "purchase_receipt"}[doctype]
	return {"created": names, "existing": frappe.get_all("Four-Point Fabric Inspection", {field: name, "docstatus": ["<", 2]}, pluck="name")}


def on_manufacture(doc, method=None):
	if doc.purpose == "Manufacture":
		_from_stock_entry(doc)


def on_receipt(doc, method=None):
	_from_purchase_receipt(doc)


def dashboard(data, field=None):
	data.setdefault("non_standard_fieldnames", {})["Four-Point Fabric Inspection"] = field or data.get("fieldname")
	data.setdefault("transactions", []).append({"label": _("Quality"), "items": ["Four-Point Fabric Inspection"]})
	return data


def work_order_dashboard(data): return dashboard(data, "work_order")
def stock_entry_dashboard(data): return dashboard(data, "stock_entry")
def purchase_receipt_dashboard(data): return dashboard(data, "purchase_receipt")
def batch_dashboard(data): return dashboard(data, "batch_no")


def carton_dashboard(data, field):
	data.setdefault("non_standard_fieldnames", {})["Carton Packing List"] = field
	for group in data.get("transactions", []):
		if group.get("label") == _("Packing"):
			group["items"].append("Carton Packing List")
			return data
	data.setdefault("transactions", []).append({"label": _("Packing"), "items": ["Carton Packing List"]})
	return data


def delivery_note_dashboard(data):
	carton_dashboard(data, "delivery_note")
	data["non_standard_fieldnames"]["Four-Point Fabric Inspection"] = "delivery_note"
	data["transactions"].append({"label": _("Quality"), "items": ["Four-Point Fabric Inspection"]})
	return data
def sales_order_dashboard(data): return carton_dashboard(data, "sales_order")
