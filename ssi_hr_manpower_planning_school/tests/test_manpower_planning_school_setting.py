# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestManpowerPlanningSchoolSetting(YamlTransactionCase):
    """Cover the manpower planning settings of the school."""

    def test_manpower_planning_school_setting(self):
        """Run the school settings, constraint and summary scenarios."""
        self.run_yaml_scenario("test_data_manpower_planning_school_setting.yaml")
