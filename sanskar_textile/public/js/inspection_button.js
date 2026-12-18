const add_fi_button = (frm) => {
	if (frm.doc.docstatus !== 1) return;
	if (frm.doctype === "Stock Entry" && frm.doc.purpose !== "Manufacture") return;
	frm.add_custom_button(__("Four-Point Fabric Inspection"), () => {
		frappe.call({
			method: "sanskar_textile.inspection_links.create_drafts",
			args: { doctype: frm.doctype, name: frm.doc.name },
			freeze: true,
			callback: ({ message: m }) => {
				const all = [...new Set([...(m.created || []), ...(m.existing || [])])];
				if (!all.length) return frappe.msgprint(__("No fabric batches found on this document."));
				if (all.length === 1) return frappe.set_route("Form", "Four-Point Fabric Inspection", all[0]);
				const f = { "Stock Entry": "stock_entry", "Work Order": "work_order", "Purchase Receipt": "purchase_receipt" }[frm.doctype];
				frappe.set_route("List", "Four-Point Fabric Inspection", { [f]: frm.doc.name });
			},
		});
	}, __("Create"));
};
["Work Order", "Stock Entry", "Purchase Receipt"].forEach((dt) => frappe.ui.form.on(dt, { refresh: add_fi_button }));
