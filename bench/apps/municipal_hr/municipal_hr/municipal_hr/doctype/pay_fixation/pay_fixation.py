# Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

import frappe
from frappe.model.document import Document

from municipal_hr.municipal_hr.service_book import add_entry


class PayFixation(Document):
	def on_submit(self):
		self._update_structure_assignment()
		add_entry(
			employee=self.employee,
			entry_type="PAY_FIXATION",
			entry_date=self.fixation_date,
			desc_en=f"Pay fixed: L{self.from_level}/C{self.from_cell} -> L{self.to_level}/C{self.to_cell}, "
			f"basic {self.old_basic} -> {self.new_basic}",
			desc_mr=f"वेतन निश्चिती: L{self.from_level}/C{self.from_cell} -> L{self.to_level}/C{self.to_cell}, "
			f"मूळ वेतन {self.old_basic} -> {self.new_basic}",
			ref_doc=self,
		)

	def _update_structure_assignment(self):
		frappe.db.set_value("Employee", self.employee, {
			"custom_matrix_level": self.to_level,
			"custom_cell_index": self.to_cell,
		})
		assignment = frappe.db.get_value(
			"Salary Structure Assignment",
			{"employee": self.employee, "docstatus": 1},
			"name",
			order_by="from_date desc",
		)
		if assignment:
			frappe.db.set_value("Salary Structure Assignment", assignment, "base", self.new_basic)
