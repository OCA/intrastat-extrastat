# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.tests import new_test_user

from odoo.addons.base.tests.common import BaseCommon


class TestHsCodeAccess(BaseCommon):
    def test_stock_manager_manages_hs_codes(self):
        user = new_test_user(
            self.env, login="hs_stock_manager", groups="stock.group_stock_manager"
        )
        hs_code = (
            self.env["hs.code"]
            .with_user(user)
            .create({"local_code": "94051000", "description": "Lamps"})
        )
        hs_code.description = "Lamps and lighting fittings"
        hs_code.unlink()
        self.assertFalse(hs_code.exists())
