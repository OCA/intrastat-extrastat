# Copyright 2026 Tecnativa - Víctor Martínez
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import models

from odoo.addons.account.models.chart_template import template


class AccountChartTemplate(models.AbstractModel):
    _inherit = "account.chart.template"

    @template(model="account.fiscal.position")
    def _get_account_fiscal_position(self, template_code):
        """Define the appropriate value (intrastat=no) as the default value, for
        example when defining a chart of accounts in a company.
        A value defined in the data of the chart of accounts is kept.
        """
        res = super()._get_account_fiscal_position(template_code=template_code)
        for vals in res.values():
            vals["intrastat"] = vals.get("intrastat") or "no"
        return res
