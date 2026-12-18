# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import importlib.util
import os

from odoo_yaml_test import YamlTransactionCase

from odoo.modules.module import get_module_path
from odoo.tests import tagged

MODULE = "ssi_hr_manpower_planning_school"
VERSION = "14.0.1.18.0"
RELATION_TABLE = "manpower_planning_assignment_homeroom_rel"


@tagged("post_install", "-at_install")
class TestHomeroomMigration(YamlTransactionCase):
    """Test the post-migration script that removes the homeroom import."""

    def setUp(self):
        """Create the schools, plannings and lines the script works on.

        The line of the homeroom type is created before the type is set
        on the school, so the fixture stays valid when a later rule
        forbids such a line on a school that has the type. The relation
        table of the removed field is created by hand, because a fresh
        install never creates it.
        """
        super().setUp()
        env = self.env
        grade_type = env["school_grade_type"].create(
            {"name": "MPP Migration Grade Type", "code": "/", "sequence": 10}
        )
        self.school_a = env["school"].create(
            {
                "name": "MPP Migration School A",
                "code": "/",
                "grade_type_id": grade_type.id,
            }
        )
        self.school_b = env["school"].create(
            {
                "name": "MPP Migration School B",
                "code": "/",
                "grade_type_id": grade_type.id,
            }
        )
        department = env["hr.department"].create({"name": "MPP Migration Dept"})
        type_model = env["manpower_planning_assignment_type"]
        self.type_homeroom = type_model.create(
            {
                "name": "MPP Migration Homeroom",
                "code": "/",
                "category": "additional",
                "hour_basis": "week",
                "default_hours": 2,
            }
        )
        self.type_other = type_model.create(
            {
                "name": "MPP Migration Other",
                "code": "/",
                "category": "additional",
                "hour_basis": "week",
                "default_hours": 1,
            }
        )
        planning_model = env["manpower_planning"]
        values = {
            "department_id": department.id,
            "date_start": "2026-07-01",
            "date_end": "2027-06-30",
        }
        self.planning_a = planning_model.create(
            dict(values, school_id=self.school_a.id)
        )
        self.planning_b = planning_model.create(
            dict(values, school_id=self.school_b.id)
        )
        self.planning_c = planning_model.create(values)
        line_model = env["manpower_planning_assignment"]
        self.line_homeroom = self._create_line(
            line_model, self.planning_a, self.type_homeroom
        )
        self.line_manual = self._create_line(
            line_model, self.planning_a, self.type_homeroom
        )
        self.line_other = self._create_line(
            line_model, self.planning_a, self.type_other
        )
        self.line_school_b = self._create_line(
            line_model, self.planning_b, self.type_homeroom
        )
        self.line_no_school = self._create_line(
            line_model, self.planning_c, self.type_homeroom
        )
        self.school_a.write({"manpower_homeroom_type_id": self.type_homeroom.id})
        env.cr.execute(
            "CREATE TABLE IF NOT EXISTS %s "
            "(assignment_id integer, homeroom_id integer)" % RELATION_TABLE
        )
        env["manpower_planning_assignment"].flush()

    def _create_line(self, line_model, planning, assignment_type):
        """Create an additional assignment line of a planning.

        :param line_model: the ``manpower_planning_assignment`` model
        :param planning: the ``manpower_planning`` record of the line
        :param assignment_type: the assignment type record of the line
        :return: the new ``manpower_planning_assignment`` record
        """
        return line_model.create(
            {
                "planning_id": planning.id,
                "type_id": assignment_type.id,
                "hours": assignment_type.default_hours,
            }
        )

    def _load_script(self):
        """Load the post-migration script of the version from its file.

        :return: the loaded script module
        """
        path = os.path.join(
            get_module_path(MODULE), "migrations", VERSION, "post-migration.py"
        )
        spec = importlib.util.spec_from_file_location("post_migration_homeroom", path)
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        return script

    def _table_exists(self):
        """Tell whether the relation table of the removed field exists.

        :return: True when the table is in the database
        """
        self.env.cr.execute("SELECT to_regclass(%s)", (RELATION_TABLE,))
        return bool(self.env.cr.fetchone()[0])

    def test_post_migration_deletes_homeroom_type_lines(self):
        """Delete only the lines of the homeroom type of their school.

        P10 (L-11): the script is loaded from its file, which a YAML
        scenario cannot do. The lines of the homeroom type, imported or
        not, of a planning whose school has the type are deleted; a line
        of another type, a line of a planning of a school without the
        type, and a line of a planning without a school stay. The
        relation table is dropped and the stored quantities of the
        plannings are rebuilt. Running the script again changes nothing.
        """
        self.assertEqual(self.planning_a.quantity_needed, 3)
        self.assertTrue(self._table_exists())
        script = self._load_script()
        script.migrate(self.env.cr, VERSION)
        self.env["manpower_planning"].invalidate_cache()
        self.assertFalse(self.line_homeroom.exists())
        self.assertFalse(self.line_manual.exists())
        self.assertTrue(self.line_other.exists())
        self.assertTrue(self.line_school_b.exists())
        self.assertTrue(self.line_no_school.exists())
        self.assertFalse(self._table_exists())
        self.assertEqual(self.planning_a.quantity_needed, 1)
        self.assertEqual(self.planning_a.quantity_vacant, 1)
        self.assertEqual(self.planning_b.quantity_needed, 1)
        script.migrate(self.env.cr, VERSION)
        self.env["manpower_planning"].invalidate_cache()
        self.assertTrue(self.line_other.exists())
        self.assertEqual(self.planning_a.quantity_needed, 1)
