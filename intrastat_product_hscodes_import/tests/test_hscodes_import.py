# Copyright 2026 ForgeFlow S.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.exceptions import MissingError

from odoo.addons.base.tests.common import BaseCommon


class TestHSCodesImport(BaseCommon):
    _test_user_groups = None

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.HSCode = cls.env["hs.code"]
        cls.Wizard = cls.env["intrastat.hscodes.import.installer"]
        cls.unit_pce = cls.env.ref("intrastat_product.intrastat_unit_pce")
        cls.lang_fr = cls.env["res.lang"]._activate_lang("fr_FR")
        cls.existing_code = cls.HSCode.create(
            {"local_code": "0101 2100", "description": "My horses"}
        )
        cls.Wizard.create({"language_id": cls.lang_fr.id}).do_import()

    def _get_code(self, local_code):
        return self.HSCode.search([("local_code", "=", local_code)])

    def test_import_codes_and_units(self):
        self.assertEqual(self._get_code("01012100"), self.existing_code)
        for local_code, unit in (
            # existing code without unit gets the one of its "80" row
            ("01012100", self.unit_pce),
            # new code whose first ("10") row has no unit
            ("01022910", self.unit_pce),
            ("01012910", self.unit_pce),
            ("44123900", self.env.ref("intrastat_product.intrastat_unit_m3")),
            ("01000000", self.env["intrastat.unit"]),
        ):
            with self.subTest(local_code=local_code):
                code = self._get_code(local_code)
                self.assertEqual(len(code), 1)
                self.assertEqual(code.intrastat_unit_id, unit)
        count = self.HSCode.search_count([])
        self.Wizard.create({}).do_import()
        self.assertEqual(self.HSCode.search_count([]), count)

    def test_import_descriptions(self):
        codes = self.HSCode.with_context(lang="fr_FR")
        for local_code, description in (
            (
                "01012100",
                (
                    "Chevaux, ânes, mulets et bardots, vivants > Chevaux "
                    "> reproducteurs de race pure"
                ),
            ),
            # TARIC subdivisions (0102291010...) do not override the CN code
            (
                "01022910",
                (
                    "Animaux vivants de l'espèce bovine > Bovins domestiques > "
                    "autres > autres > d'un poids n'excédant pas 80 kg"
                ),
            ),
        ):
            with self.subTest(local_code=local_code):
                code = codes.search([("local_code", "=", local_code)])
                self.assertEqual(code.description, description)
        self.assertFalse(codes.search_count([("description", "like", "|")]))
        self.assertEqual(
            self.existing_code.with_context(lang="en_US").description, "My horses"
        )

    def test_missing_language_file(self):
        lang_nl = self.env["res.lang"]._activate_lang("nl_NL")
        with self.assertRaises(MissingError):
            self.Wizard.create({"language_id": lang_nl.id}).do_import()
