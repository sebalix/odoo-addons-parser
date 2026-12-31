# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

import pathlib
import tempfile
import unittest

from odoo_addons_parser import OdooParser


class TestOdooLocal(unittest.TestCase):
    def test_empty_addons_path(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            (root / "odoo" / "addons").mkdir(parents=True)
            module = root / "addons" / "example"
            module.mkdir(parents=True)
            (module / "__manifest__.py").write_text("{}")
            data = OdooParser(root, code_stats=False).to_dict()
            self.assertEqual(list(data), ["example"])

    def test_merge_base_models_into_last_module(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            module = root / "odoo" / "addons" / "base"
            module.mkdir(parents=True)
            (root / "odoo" / "models.py").write_text("class BaseModel:\n    pass\n")
            (module / "__manifest__.py").write_text("{}")
            (module / "partner.py").write_text(
                "class Partner(models.Model):\n    _name = 'res.partner'\n"
            )
            data = OdooParser(root, code_stats=False, base_models_key="base").to_dict()
            self.assertEqual(set(data["base"]["models"]), {"BaseModel", "res.partner"})
