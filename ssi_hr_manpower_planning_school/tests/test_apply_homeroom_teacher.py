# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestApplyHomeroomTeacher(YamlTransactionCase):
    """Cover the apply of homeroom teachers from a planning."""

    def test_apply_homeroom_teacher(self):
        """Run the apply, report, idempotency and guard scenarios."""
        self.run_yaml_scenario("test_data_apply_homeroom_teacher.yaml")
