# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import PropertyMock, patch

from odoo_addons_parser import ModuleParser, OdooParser

from . import common


class TestDataScan(common.CommonCase):
    def test_manifest_read_once_per_data_scan(self):
        with patch.object(ModuleParser, "manifest", new_callable=PropertyMock) as read:
            read.return_value = self.module_manifest
            mod = self._run_module_parser(code_stats=False, scan_models=False)
            read.assert_called_once_with()
        self.assertEqual(set(mod.data), set(self.module_data))
        self.assertEqual(set(mod.demo), set(self.module_demo))

    def test_ignored_data_files_do_not_read_manifest(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "__manifest__.py").write_text("{}")
            for subdir in ("static", "tests"):
                (path / subdir).mkdir()
                (path / subdir / "test.xml").write_text("<odoo/>")
            with patch.object(
                ModuleParser, "manifest", new_callable=PropertyMock
            ) as read:
                ModuleParser(path, code_stats=False, scan_models=False)
                read.assert_not_called()

    def test_data_scan_manifest_paths(self):
        with TemporaryDirectory() as folder:
            path = Path(folder)
            manifest = {
                "data": ["./res.partner.csv"],
                "demo": ["res.partner.csv", "demo.xml"],
            }
            (path / "__manifest__.py").write_text(repr(manifest))
            (path / "res.partner.csv").write_text("id,name\npartner,Partner\n")
            for name in ("demo", "unlisted"):
                (path / f"{name}.xml").write_text(
                    f'<odoo><record id="{name}" model="res.partner"/></odoo>'
                )
            mod = ModuleParser(path, code_stats=False, scan_models=False)
            self.assertEqual(
                {r["id"]: r["loaded"] for r in mod.data["res.partner"]},
                {"partner": True, "unlisted": False},
            )
            self.assertEqual([r["id"] for r in mod.demo["res.partner"]], ["demo"])

    def test_to_dict_no_scan_data(self):
        repo = self._run_repo_parser(scan_data=False)
        expected = self.module_to_dict.copy()
        del expected["data"], expected["demo"]
        self.assertDictEqual(repo.to_dict(), {self.module_name: expected})

    def test_odoo_parser_disable_all_scans(self):
        parser = OdooParser(
            self.repo_path.parent,
            addons_paths=(self.repo_path.name,),
            code_stats=False,
            scan_models=False,
            scan_data=False,
        )
        expected = {"name": self.module_name, "manifest": self.module_manifest}
        self.assertDictEqual(parser.to_dict(), {self.module_name: expected})
