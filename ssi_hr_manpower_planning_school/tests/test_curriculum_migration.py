# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import importlib.util
import os

from odoo_yaml_test import YamlTransactionCase

from odoo.modules.module import get_module_path
from odoo.tests import tagged

MODULE = "ssi_hr_manpower_planning_school"
VERSION = "14.0.1.21.0"


@tagged("post_install", "-at_install")
class TestCurriculumMigration(YamlTransactionCase):
    """Test the post-migration script of the curriculums of a planning."""

    def setUp(self):
        """Create a planning with the removed single curriculum column.

        A fresh install never creates the column of the removed field, so
        it is added by hand and filled for one of the two plannings.
        """
        super().setUp()
        env = self.env
        grade_type = env["school_grade_type"].create(
            {"name": "MPP Curriculum Grade Type", "code": "/", "sequence": 10}
        )
        grade = env["school_grade"].create(
            {
                "name": "MPP Curriculum Grade",
                "code": "/",
                "sequence": 10,
                "type_id": grade_type.id,
            }
        )
        school = env["school"].create(
            {
                "name": "MPP Curriculum School",
                "code": "/",
                "grade_type_id": grade_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "MPP Curriculum Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        self.curriculum = env["school_curriculum"].create(
            {
                "title": "MPP Migrated Curriculum",
                "school_id": school.id,
                "academic_year_id": year.id,
                "grade_id": grade.id,
                "effective_start": "2026-07-01",
                "effective_end": "2027-06-30",
            }
        )
        department = env["hr.department"].create({"name": "MPP Curriculum Dept"})
        values = {
            "department_id": department.id,
            "date_start": "2026-07-01",
            "date_end": "2027-06-30",
            "school_id": school.id,
        }
        self.planning_with = env["manpower_planning"].create(values)
        self.planning_without = env["manpower_planning"].create(values)
        env["manpower_planning"].flush()
        env.cr.execute(
            "ALTER TABLE manpower_planning "
            "ADD COLUMN IF NOT EXISTS curriculum_id integer"
        )
        env.cr.execute(
            "UPDATE manpower_planning SET curriculum_id = %s WHERE id = %s",
            (self.curriculum.id, self.planning_with.id),
        )

    def _load_script(self):
        """Load the post-migration script of the version from its file.

        :return: the loaded script module
        """
        path = os.path.join(
            get_module_path(MODULE), "migrations", VERSION, "post-migration.py"
        )
        spec = importlib.util.spec_from_file_location("post_migration_curriculum", path)
        script = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(script)
        return script

    def test_post_migration_copies_the_curriculum(self):
        """Copy the old curriculum column into the new curriculums.

        P10 (L-11): the script is loaded from its file, which a YAML
        scenario cannot do. The planning with a curriculum gets it, the
        planning without one stays empty, and running the script again
        changes nothing.
        """
        script = self._load_script()
        script.migrate(self.env.cr, VERSION)
        self.assertEqual(self.planning_with.curriculum_ids, self.curriculum)
        self.assertFalse(self.planning_without.curriculum_ids)
        script.migrate(self.env.cr, VERSION)
        self.env["manpower_planning"].invalidate_cache()
        self.assertEqual(self.planning_with.curriculum_ids, self.curriculum)
