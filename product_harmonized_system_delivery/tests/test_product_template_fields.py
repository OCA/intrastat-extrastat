from lxml import etree

from odoo.addons.base.tests.common import BaseCommon


class TestProductTemplateFields(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.country = cls.env.ref("base.us")
        cls.HS1 = cls.env["hs.code"].create(
            {
                "local_code": "12345678",
                "description": "Test Description",
            }
        )
        cls.product_tmpl = cls.env["product.template"].create(
            {
                "name": "Test Product Template",
                "hs_code_id": cls.HS1.id,
                "origin_country_id": cls.country.id,
            }
        )

        cls.Product = cls.product_tmpl.product_variant_id
        cls.HS2 = cls.env["hs.code"].create(
            {"local_code": "87654321", "description": "Other"}
        )

    def test_product_template_field_values(self):
        """Verifies that custom fields overwrite Odoo fields"""
        self.assertEqual(
            self.product_tmpl.hs_code,
            self.HS1.hs_code,
            "The HS code did not overwrite the original value as expected.",
        )
        self.assertEqual(
            self.product_tmpl.country_of_origin,
            self.country,
            "The country of origin did not overwrite the original value as expected.",
        )

    def test_product_variant_field_values(self):
        """The variant fields, used by the documents, follow the template"""
        self.assertEqual(self.Product.hs_code, self.HS1.hs_code)
        self.assertEqual(self.Product.country_of_origin, self.country)
        self.product_tmpl.sudo().hs_code_id = self.HS2
        self.assertEqual(self.Product.hs_code, self.HS2.hs_code)

    def test_native_fields_hidden_on_variants(self):
        """The native fields are hidden in the variant form and list views"""
        for view_xmlid, attribute in (
            ("product.product_normal_form_view", "invisible"),
            ("product.product_product_tree_view", "column_invisible"),
        ):
            # The combined arch: get_view() drops the always invisible fields
            arch = etree.fromstring(self.env.ref(view_xmlid).sudo().get_combined_arch())
            for field_name in ("hs_code", "country_of_origin"):
                nodes = arch.xpath(f"//field[@name='{field_name}']")
                self.assertTrue(nodes)
                for node in nodes:
                    self.assertEqual(node.get(attribute), "1")
