# Copyright 2026 ForgeFlow S.L. (https://www.forgeflow.com)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ProductProduct(models.Model):
    _inherit = "product.product"

    # Since 19.0 the standard fields are stored on the variants (the template
    # ones are computed from them) and the variant ones are used by the
    # documents (e.g. the delivery slip): take them from the template too
    hs_code = fields.Char(related="product_tmpl_id.hs_code_id.hs_code", store=True)
    country_of_origin = fields.Many2one(
        related="product_tmpl_id.origin_country_id", store=True
    )
