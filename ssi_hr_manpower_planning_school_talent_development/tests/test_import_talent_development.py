# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestImportTalentDevelopment(YamlTransactionCase):
    """Scenario tests of the import of the talent development coaches."""

    def test_import_talent_development(self):
        """Run the import talent development coaches YAML scenarios."""
        self.run_yaml_scenario("test_data_import_talent_development.yaml")
