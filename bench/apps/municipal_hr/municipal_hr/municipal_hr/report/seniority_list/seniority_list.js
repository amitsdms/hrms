// Copyright (c) 2026, Stark Digital Media Services Pvt. Ltd.

frappe.query_reports["Seniority List"] = {
	filters: [
		{
			fieldname: "designation",
			label: __("Designation"),
			fieldtype: "Link",
			options: "Designation",
			reqd: 1,
		},
	],
	onload(report) {
		report.page.add_inner_button(__("Generate Snapshot"), () => {
			const designation = report.get_filter_value("designation");
			if (!designation) {
				frappe.msgprint(__("Select a Designation first"));
				return;
			}
			frappe.call({
				method: "municipal_hr.municipal_hr.doctype.seniority_snapshot.seniority_snapshot.generate",
				args: { designation },
				callback: () => report.refresh(),
			});
		});
	},
};
