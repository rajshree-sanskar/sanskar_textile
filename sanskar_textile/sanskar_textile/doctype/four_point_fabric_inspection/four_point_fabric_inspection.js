frappe.ui.form.on("Four-Point Fabric Inspection", {
	refresh(frm) {
		if (frm.doc.docstatus === 1 && frm.doc.result === "Fail")
			frm.dashboard.set_headline_alert(__("Batch is on QUALITY HOLD"), "red");
	},
});
