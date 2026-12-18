"""Custom Number Card methods for the Textile Operations dashboard.

Each returns the value plus the report or list a click should open, so every card is a drill-down.
"""
import frappe

GARMENT_ROOTS = ("Garments", "Uniform Garments")   # item-group trees that hold finished garments (earlier brand build / uniform build)


def garment_groups():
	"""Every item group under the garment roots, so cards and reports work for any garment catalogue."""
	out = set()
	for root in GARMENT_ROOTS:
		if frappe.db.exists("Item Group", root):
			lft, rgt = frappe.db.get_value("Item Group", root, ["lft", "rgt"])
			out |= set(frappe.get_all("Item Group", {"lft": [">=", lft], "rgt": ["<=", rgt]}, pluck="name"))
	return tuple(out) or ("",)


def _res(value, fieldtype="Int", report=None, doctype=None, options=None):
	route = ["query-report", report] if report else ["List", doctype]
	return {"value": value or 0, "fieldtype": fieldtype, "route": route, "route_options": options or {},
		**({"options": "INR"} if fieldtype == "Currency" else {})}


@frappe.whitelist()
def active_employees(filters=None):
	return _res(frappe.db.count("Employee", {"status": "Active"}), report="Employee Job Card Productivity")


@frappe.whitelist()
def machine_hours(filters=None):
	mins = frappe.db.sql("select sum(total_time_in_mins) from `tabJob Card` where docstatus = 1")[0][0]
	return _res(round((mins or 0) / 60), "Int", report="Workstation Utilisation")


@frappe.whitelist()
def completed_work_orders(filters=None):
	return _res(frappe.db.count("Work Order", {"status": "Completed", "docstatus": 1}), report="Production by Vertical")


@frappe.whitelist()
def active_skus(filters=None):
	n = frappe.db.count("Item", {"disabled": 0, "has_variants": 0, "item_group": ["in", garment_groups()]})
	return _res(n, doctype="Item", options={"has_variants": 0, "item_group": ["in", list(garment_groups())]})


@frappe.whitelist()
def garment_pieces_in_stock(filters=None):
	q = frappe.db.sql("""select sum(bin.actual_qty) from `tabBin` bin join `tabItem` i on i.name = bin.item_code
		where i.item_group in %s and bin.actual_qty > 0""", (garment_groups(),))[0][0]
	return _res(round(q or 0), report="Stock Balance")


@frappe.whitelist()
def sales_value(filters=None):
	v = frappe.db.sql("select sum(grand_total) from `tabSales Order` where docstatus = 1")[0][0]
	return _res(v, "Currency", report="SKU Sales Analysis")


@frappe.whitelist()
def stock_value(filters=None):
	v = frappe.db.sql("select sum(stock_value) from `tabBin` where actual_qty > 0")[0][0]
	return _res(v, "Currency", report="Stock by Plant")


@frappe.whitelist()
def inspections_done(filters=None):
	return _res(frappe.db.count("Four-Point Fabric Inspection", {"docstatus": 1}), report="Four-Point Fabric Inspection Register")


@frappe.whitelist()
def pass_rate(filters=None):
	done = frappe.db.count("Four-Point Fabric Inspection", {"docstatus": 1})
	ok = frappe.db.count("Four-Point Fabric Inspection", {"docstatus": 1, "result": "Pass"})
	return _res(round(ok * 100 / done, 1) if done else 0, "Percent", report="Four-Point Fabric Inspection Register")


@frappe.whitelist()
def inspections_pending(filters=None):
	return _res(frappe.db.count("Four-Point Fabric Inspection", {"docstatus": 0}), doctype="Four-Point Fabric Inspection", options={"docstatus": 0})


# ---- orders & cash ------------------------------------------------------------------------------------
@frappe.whitelist()
def orders_to_deliver(filters=None):
	n = frappe.db.count("Sales Order", {"docstatus": 1, "status": ["in", ["To Deliver and Bill", "To Deliver"]]})
	return _res(n, doctype="Sales Order", options={"status": ["in", ["To Deliver and Bill", "To Deliver"]]})


@frappe.whitelist()
def invoices_outstanding(filters=None):
	v = frappe.db.sql("select sum(outstanding_amount) from `tabSales Invoice` where docstatus = 1")[0][0]
	return _res(v, "Currency", doctype="Sales Invoice", options={"outstanding_amount": [">", 0]})


# ---- production ----------------------------------------------------------------------------------------
@frappe.whitelist()
def pieces_produced(filters=None):
	q = frappe.db.sql("""select sum(wo.produced_qty) from `tabWork Order` wo join `tabItem` i on i.name = wo.production_item
		where wo.docstatus = 1 and i.item_group in %s""", (garment_groups(),))[0][0]
	return _res(round(q or 0), doctype="Work Order", options={"status": "Completed"})


@frappe.whitelist()
def second_quality_pieces(filters=None):
	q = frappe.db.sql("select sum(actual_qty) from `tabBin` where warehouse like %s and actual_qty > 0", ("%Second Quality%",))[0][0]
	return _res(round(q or 0), doctype="Bin", options={"warehouse": ["like", "%Second Quality%"]})


# ---- quality --------------------------------------------------------------------------------------------


@frappe.whitelist()
def cartons_recount(filters=None):
	return _res(frappe.db.count("Carton Packing List", {"status": "Recount Needed"}), doctype="Carton Packing List", options={"status": "Recount Needed"})


# ---- floor & industrial engineering ---------------------------------------------------------------------
@frappe.whitelist()
def machines_attention(filters=None):
	n = frappe.db.count("Workstation", {"disabled": 0, "status": ["in", ["Maintenance", "Problem"]]})
	return _res(n, doctype="Workstation", options={"status": ["in", ["Maintenance", "Problem"]]})
