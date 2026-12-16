# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestImportHomeroom(YamlTransactionCase):
    """Cover the import of homeroom teachers into a planning."""

    def test_import_homeroom(self):
        """Run the grouping, idempotency, skip and guard scenarios."""
        self.run_yaml_scenario("test_data_import_homeroom.yaml")
