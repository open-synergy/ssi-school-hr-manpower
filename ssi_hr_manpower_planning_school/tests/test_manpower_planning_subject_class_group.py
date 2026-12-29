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

    def test_group_count_planned_sums_per_subject_and_grade(self):
        """Return the planned groups summed per subject and grade.

        Pure Python, trigger P1 (L-01): the ``call`` action discards the
        return value, so YAML cannot assert the dictionary of the
        extension point. The lines of one subject and grade are added up,
        another subject has its own key, and no line gives an empty
        dictionary.
        """
        env = self.env
        grade_type = env["school_grade_type"].create(
            {"name": "MPP Planned Grade Type", "code": "/", "sequence": 10}
        )
        grade = env["school_grade"].create(
            {
                "name": "MPP Planned Grade",
                "code": "/",
                "sequence": 10,
                "type_id": grade_type.id,
            }
        )
        subject_a, subject_b = [
            env["school_subject"].create(
                {"name": name, "code": "/", "grade_ids": [(6, 0, grade.ids)]}
            )
            for name in ("MPP Planned Subject A", "MPP Planned Subject B")
        ]
        school = env["school"].create(
            {
                "name": "MPP Planned School",
                "code": "/",
                "grade_type_id": grade_type.id,
            }
        )
        department = env["hr.department"].create({"name": "MPP Planned Dept"})
        planning = env["manpower_planning"].create(
            {
                "department_id": department.id,
                "school_id": school.id,
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        lines = env["manpower_planning_teaching"]
        for subject, group_count in (
            (subject_a, 1),
            (subject_a, 2),
            (subject_b, 1),
        ):
            lines |= lines.create(
                {
                    "planning_id": planning.id,
                    "subject_id": subject.id,
                    "grade_id": grade.id,
                    "load_basis": "group",
                    "group_count": group_count,
                }
            )

        self.assertEqual(
            planning._get_group_count_planned(lines),
            {(subject_a, grade): 3, (subject_b, grade): 1},
        )
        self.assertEqual(planning._get_group_count_planned(lines.browse()), {})
