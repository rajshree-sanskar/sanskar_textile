import frappe
from frappe.model.document import Document
from frappe.utils import flt, time_diff_in_seconds, get_datetime


class CartonPackingList(Document):
	def validate(self):
		if not self.barcode and self.name and not str(self.name).startswith("new-"):
			self.barcode = self.name   # unique CODE128 value = the packing list ID
		self.total_qty = sum(int(r.qty or 0) for r in self.items)
		if flt(self.expected_weight_kg):
			self.weight_variance_pct = round((flt(self.actual_weight_kg) - flt(self.expected_weight_kg)) / flt(self.expected_weight_kg) * 100, 2)
		bad = abs(flt(self.weight_variance_pct)) > 5
		self.status = "Recount Needed" if bad and not self.recount_done else "Packed"

	def after_insert(self):
		if not self.barcode:
			self.db_set("barcode", self.name)
