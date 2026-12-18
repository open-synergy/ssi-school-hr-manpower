# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestManpowerPlanningHomeroom(YamlTransactionCase):
    """Cover the homeroom teacher plan of the manpower planning."""

    def test_manpower_planning_homeroom(self):
        """Run the homeroom teacher plan scenarios."""
        self.run_yaml_scenario("test_data_manpower_planning_homeroom.yaml")
