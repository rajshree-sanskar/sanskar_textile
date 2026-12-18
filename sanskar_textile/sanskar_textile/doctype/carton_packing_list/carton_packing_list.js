frappe.ui.form.on("Carton Packing List", {
	refresh(frm) {
		if (frm.is_new()) return;
		frm.add_custom_button(__("Print Carton Label"), () => {
			const q = new URLSearchParams({doctype: frm.doctype, name: frm.doc.name, format: "Carton Packing Label", no_letterhead: 1, trigger_print: 1});
			window.open("/printview?" + q.toString());
		}, __("Print"));
	},
});
