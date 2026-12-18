frappe.ui.form.on("BOM", {
	refresh(frm) {
		if (frm.doc.docstatus !== 1 || frm.doc.tx_bom_stage !== "Sample") return;
		frm.add_custom_button(__("Bulk BOM from Sample"), () => {
			frappe.prompt({ fieldname: "wastage_pct", label: __("Extra wastage allowance on materials (%)"), fieldtype: "Percent", default: 5 }, (v) => {
				frappe.call({ method: "sanskar_textile.events.make_bulk_bom", args: { sample_bom: frm.doc.name, wastage_pct: v.wastage_pct }, freeze: true,
					callback: (r) => r.message && frappe.set_route("Form", "BOM", r.message) });
			}, __("Make Bulk BOM"));
		}, __("Create"));
	},
});
