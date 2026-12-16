# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestImportDutyRoster(YamlTransactionCase):
    """Scenario tests of the import of the duty roster."""

    def test_import_duty_roster(self):
        """Run the import duty roster YAML scenarios."""
        self.run_yaml_scenario("test_data_import_duty_roster.yaml")
