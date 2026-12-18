# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestGenerateTeachingAssignmentAction(YamlTransactionCase):
    """Cover the button action that opens the generate wizard."""

    def test_action_generate_teaching_assignment(self):
        """Assert the button action opens the wizard of the planning.

        Pure Python — trigger P1 (L-01: ``call`` discards the method
        return value, so the returned act_window dict can't be asserted
        from YAML).
        """
        department = self.env["hr.department"].create({"name": "MPPG Action Dept"})
        planning = self.env["manpower_planning"].create(
            {
                "department_id": department.id,
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        action = planning.action_generate_teaching_assignment()
        self.assertEqual(action["type"], "ir.actions.act_window")
        self.assertEqual(action["res_model"], "generate_teaching_assignment")
        self.assertEqual(action["target"], "new")
        self.assertEqual(action["context"]["default_planning_id"], planning.id)
