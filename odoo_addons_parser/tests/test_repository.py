# Copyright 2025 Sebastien Alix <https://github.com/sebalix>
# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).

import copy
import pathlib
import tempfile

from odoo_addons_parser import ModuleParser, RepositoryParser

from . import common


class TestRepository(common.CommonCase):
    def test_init(self):
        repo = self._run_repo_parser()
        self.assertEqual(repo.name, self.repo_name)
        self.assertTrue(repo.module_paths)

    def test_manifest_directory_is_not_a_module(self):
        with tempfile.TemporaryDirectory() as folder:
            module = pathlib.Path(folder) / "candidate"
            (module / "__manifest__.py").mkdir(parents=True)
            self.assertEqual(RepositoryParser(folder).to_dict(), {})
            with self.assertRaises(ValueError):
                ModuleParser(module)

    def test_broken_manifest_symlink(self):
        with tempfile.TemporaryDirectory() as folder:
            module = pathlib.Path(folder) / "candidate"
            module.mkdir()
            try:
                (module / "__openerp__.py").symlink_to("missing.py")
            except (NotImplementedError, OSError) as exc:
                self.skipTest(f"Cannot create symlinks: {exc}")
            self.assertEqual(RepositoryParser(folder).module_paths, [])

    def test_non_file_does_not_shadow_valid_manifest(self):
        with tempfile.TemporaryDirectory() as folder:
            module = pathlib.Path(folder) / "candidate"
            (module / "__openerp__.py").mkdir(parents=True)
            (module / "__manifest__.py").write_text("{'name': 'Test'}")
            data = RepositoryParser(folder).to_dict()
            self.assertEqual(data["candidate"]["manifest"], {"name": "Test"})

    def test_to_dict(self):
        repo = self._run_repo_parser()
        repo_data = self._order_repo_data(repo.to_dict())
        self.assertDictEqual(repo_data, {self.module_name: self.module_to_dict})

    def test_to_dict_no_code_stats(self):
        repo = self._run_repo_parser(code_stats=False)
        mod_to_dict = copy.deepcopy(self.module_to_dict)
        del mod_to_dict["code"]
        repo_data = self._order_repo_data(repo.to_dict())
        self.assertDictEqual(repo_data, {self.module_name: mod_to_dict})

    def test_to_dict_no_scan_models(self):
        repo = self._run_repo_parser(scan_models=False)
        mod_to_dict = copy.deepcopy(self.module_to_dict)
        del mod_to_dict["models"]
        repo_data = self._order_repo_data(repo.to_dict())
        self.assertDictEqual(repo_data, {self.module_name: mod_to_dict})
