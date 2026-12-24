# Copyright 2021 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from unittest.mock import patch

from odoo.exceptions import AccessError
from odoo.tests import new_test_user
from odoo.tests.common import TransactionCase
from odoo.tools.translate import code_translations

from odoo.addons.base.tests.common import BaseCommon

from .common import IntrastatProductCommon


class TestIntrastatCompany(IntrastatProductCommon):
    """Tests for this module"""

    def test_company_values(self):
        # Exempt for arrivals and dispatches => exempt
        self.demo_company.update(
            {
                "intrastat_arrivals": "exempt",
                "intrastat_dispatches": "exempt",
            }
        )
        self.assertEqual("exempt", self.demo_company.intrastat)

        # Extended for arrivals or dispatches => extended
        self.demo_company.update(
            {
                "intrastat_arrivals": "extended",
            }
        )
        self.assertEqual("extended", self.demo_company.intrastat)

        # standard for arrivals or dispatches => standard
        self.demo_company.update(
            {
                "intrastat_arrivals": "exempt",
                "intrastat_dispatches": "standard",
            }
        )
        self.assertEqual("standard", self.demo_company.intrastat)


class TestIntrastatProductCase(TestIntrastatCompany, TransactionCase):
    """Test Intrastat Product"""


class TestIntrastatLevels(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.settings_user = new_test_user(
            cls.env, login="intrastat_settings", groups="base.group_system"
        )
        cls.basic_user = new_test_user(
            cls.env, login="intrastat_basic", groups="base.group_user"
        )

    def _get_selection(self, model_name, field_name, lang):
        return (
            self.env[model_name]
            .with_user(self.settings_user)
            .with_context(lang=lang)
            .fields_get([field_name], ["selection"])[field_name]["selection"]
        )

    def test_levels_translated(self):
        self.env["res.lang"]._activate_lang("fr_FR")
        translations = {
            "Exempt": "Translated exempt",
            "Standard": "Translated standard",
            "Extended": "Translated extended",
        }
        for model_name in ("res.company", "res.config.settings"):
            for field_name in ("intrastat_arrivals", "intrastat_dispatches"):
                with (
                    self.subTest(model_name=model_name, field_name=field_name),
                    patch.dict(
                        code_translations.python_translations,
                        {("intrastat_product", "fr_FR"): translations},
                    ),
                ):
                    self.assertEqual(
                        self._get_selection(model_name, field_name, "fr_FR"),
                        [
                            ("exempt", "Translated exempt"),
                            ("standard", "Translated standard"),
                            ("extended", "Translated extended"),
                        ],
                    )
                    self.assertEqual(
                        self._get_selection(model_name, field_name, None),
                        [
                            ("exempt", "Exempt"),
                            ("standard", "Standard"),
                            ("extended", "Extended"),
                        ],
                    )

    def test_levels_settings(self):
        company = self.env["res.company"].create({"name": "Intrastat company"})
        self.assertEqual(company.intrastat_arrivals, "extended")
        self.assertEqual(company.intrastat_dispatches, "extended")
        self.settings_user.company_ids += company
        vals = {
            "company_id": company.id,
            "intrastat_arrivals": "exempt",
            "intrastat_dispatches": "standard",
        }
        res_config_settings = self.env["res.config.settings"]
        res_config_settings.with_user(self.settings_user).create(vals)
        self.assertEqual(company.intrastat_arrivals, "exempt")
        self.assertEqual(company.intrastat_dispatches, "standard")
        with self.assertRaises(AccessError):
            res_config_settings.with_user(self.basic_user).create(vals)
