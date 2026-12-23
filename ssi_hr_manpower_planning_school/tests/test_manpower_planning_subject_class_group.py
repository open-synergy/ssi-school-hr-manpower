# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestManpowerPlanningSubjectClassGroup(YamlTransactionCase):
    """Cover the manpower planning of subject class groups.

    The scenarios exercise the lines of the load basis Subject Class
    Group: generation from the curriculum, projection and reload of the
    number of students, the number of groups, the realization views and
    the teaching assignment wizard.
    """

    def test_manpower_planning_subject_class_group(self):
        """Run the subject class group scenarios."""
        self.run_yaml_scenario("test_data_manpower_planning_subject_class_group.yaml")
