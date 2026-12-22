from odoo.tests import HttpCase, new_test_user, tagged

from ..hooks import BILL_CREATION_GROUP

# Select an order in the list and tell if the "Upload Bill" button is shown.
CODE = """
(async () => {
    const waitFor = async (find) => {
        for (let i = 0; i < 100; i++) {
            const found = find();
            if (found) { return found; }
            await new Promise((resolve) => setTimeout(resolve, 100));
        }
        throw new Error("Timeout waiting for the list");
    };
    const checkbox = await waitFor(() => document.querySelector(".o_data_row .o_list_record_selector input"));
    checkbox.click();
    await waitFor(() => document.querySelector(".o_selection_box, .o_list_selection_box"));
    await new Promise((resolve) => setTimeout(resolve, 500));
    const shown = [...document.querySelectorAll("button")].some((el) => el.textContent.trim() === "Upload Bill");
    if (shown !== %s) {
        throw new Error("Upload Bill shown: " + shown);
    }
    console.log("test successful");
})();
"""


@tagged("post_install", "-at_install")
class TestUploadBillButton(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env["purchase.order"].create({"partner_id": cls.env["res.partner"].create({"name": "Vendor"}).id})

    def _check_button(self, login, groups, shown):
        user = new_test_user(self.env, login=login, groups=groups)
        # A dark system theme makes Odoo Enterprise reload the page once.
        if "color_scheme" in user._fields:
            self.env["res.users.settings"]._find_or_create_for_user(user).color_scheme = "light"
        self.browser_js("/odoo/action-purchase.purchase_rfq", CODE % shown, login=login)

    def test_hidden_without_permission(self):
        self._check_button("upload_no_permission", "purchase.group_purchase_manager", "false")

    def test_shown_with_permission(self):
        self._check_button("upload_permission", f"purchase.group_purchase_manager,{BILL_CREATION_GROUP}", "true")
