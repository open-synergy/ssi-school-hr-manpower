# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestManpowerPlanningSubSubject(YamlTransactionCase):
    """Cover the manpower planning of subjects with sub subjects."""

    def test_manpower_planning_sub_subject(self):
        """Run the generation, assignment, recap and group scenarios.

        The group scenarios include the group count warning of the
        planning.
        """
        self.run_yaml_scenario("test_data_manpower_planning_sub_subject.yaml")

    def test_split_manpower_weekly_hours(self):
        """Split the manpower hours by the largest remainder.

        Python is used because the method only returns a value: P1
        (L-01).
        """
        env = self.env
        grade_type = env["school_grade_type"].create(
            {"name": "SSS Split Grade Type", "code": "/", "sequence": 10}
        )
        school = env["school"].create(
            {
                "name": "SSS Split School",
                "code": "/",
                "grade_type_id": grade_type.id,
            }
        )
        grade = env["school_grade"].create(
            {
                "name": "SSS Split Grade",
                "code": "/",
                "sequence": 10,
                "type_id": grade_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "SSS Split Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        curriculum = env["school_curriculum"].create(
            {
                "title": "SSS Split Curriculum",
                "school_id": school.id,
                "academic_year_id": year.id,
                "grade_id": grade.id,
                "effective_start": "2026-07-01",
                "effective_end": "2027-06-30",
                "effective_weeks": 36,
            }
        )
        cases = [
            # yearly hours, block, weekly hours of the rows, expected
            (180, 0, (2, 3), [2, 3]),
            (144, 5, (2, 3), [2, 2]),
            (36, 5, (2, 3), [0, 1]),
            (36, 2, (1, 1), [1, 0]),
            (36, 0, (), []),
        ]
        for index, (yearly, block, weekly, expected) in enumerate(cases):
            with self.subTest(yearly=yearly, block=block, weekly=weekly):
                line = self._create_split_line(
                    curriculum, grade, index, yearly, block, weekly
                )
                result = line._split_manpower_weekly_hours()
                rows = line.sub_subject_ids.sorted("id")
                self.assertEqual([result[row] for row in rows], expected)

    def _create_split_line(self, curriculum, grade, index, yearly, block, weekly):
        """Create a curriculum line with one sub subject row per hour.

        :param curriculum: the draft ``school_curriculum`` of the line
        :param grade: the ``school_grade`` of the line
        :param int index: number that keeps the names apart
        :param int yearly: intracurricular yearly hours of the line
        :param int block: block weekly hours of the line
        :param tuple weekly: weekly hours of each sub subject row
        :return: the ``school_curriculum_line`` record
        """
        env = self.env
        subject = env["school_subject"].create(
            {
                "name": "SSS Split Subject %s" % index,
                "code": "SSSSPL%s" % index,
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        rows = []
        for position, hours in enumerate(weekly):
            sub_subject = env["school_sub_subject"].create(
                {
                    "name": "SSS Split Sub %s %s" % (index, position),
                    "code": "SSSSPS%s%s" % (index, position),
                    "subject_id": subject.id,
                }
            )
            rows.append(
                (0, 0, {"sub_subject_id": sub_subject.id, "weekly_hours": hours})
            )
        return env["school_curriculum_line"].create(
            {
                "curriculum_id": curriculum.id,
                "subject_id": subject.id,
                "grade_id": grade.id,
                "intracurricular_yearly_hours": yearly,
                "block_weekly_hours": block,
                "total_class": 1,
                "sub_subject_ids": rows,
            }
        )
