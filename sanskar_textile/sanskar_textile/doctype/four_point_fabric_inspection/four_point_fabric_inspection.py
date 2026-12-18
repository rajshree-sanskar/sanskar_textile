import frappe
from frappe import _
from frappe.model.document import Document


def points_for(size):
	return 1 if size <= 3 else 2 if size <= 6 else 3 if size <= 9 else 4


class FourPointFabricInspection(Document):
	def validate(self):
		for d in self.defects:
			d.points = points_for(d.defect_size_inch or 0)
		self.total_points = sum(d.points for d in self.defects)
		area = (self.length_yards or 0) * (self.width_inch or 0) / 36  # sq yd
		self.points_per_100_sqyd = round(self.total_points * 100 / area, 2) if area else 0
		self.result = "Pass" if self.points_per_100_sqyd <= (self.max_points_allowed or 40) else "Fail"

	def on_submit(self):
		if not self.batch_no:
			return  # non-batch receipt (trims, packing): inspection recorded against the receipt only
		status = "Passed" if self.result == "Pass" else "Hold"
		frappe.db.set_value("Batch", self.batch_no, {"tx_qc_status": status, "tx_width": self.width_inch,
			"tx_shrinkage": self.shrinkage_pct, "tx_shade": self.shade or frappe.db.get_value("Batch", self.batch_no, "tx_shade")})

	def on_cancel(self):
		if not self.batch_no:
			return
		frappe.db.set_value("Batch", self.batch_no, "tx_qc_status", "Pending")
