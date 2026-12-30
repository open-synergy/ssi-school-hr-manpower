# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase, not HttpCase: in 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where the Pre-Condition below is
# built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiManpowerPlanningSubSubject(HttpSavepointCase):
    """Tour test of the generation of sub subject teaching."""

    @classmethod
    def setUpClass(cls):
        """Create a draft planning of a curriculum with two sub subjects.

        The Pre-Condition of the work instruction asks for a draft
        planning with a school, an academic year and an On Progress
        curriculum whose line has sub subjects, a class of the school with
        its homeroom in a term, and an employee per sub subject. The
        planning gets an explicit ``user_id`` so the internal user record
        rule cannot hide it from the tour session.
        """
        super().setUpClass()
        env = cls.env
        admin = env.ref("base.user_admin")
        grade_type = env["school_grade_type"].create(
            {"name": "Tour SSS Grade Type", "code": "/", "sequence": 10}
        )
        school = env["school"].create(
            {
                "name": "Tour SSS School",
                "code": "/",
                "grade_type_id": grade_type.id,
            }
        )
        grade = env["school_grade"].create(
            {
                "name": "Tour SSS Grade",
                "code": "/",
                "sequence": 10,
                "type_id": grade_type.id,
            }
        )
        grade_class = env["school_grade_class"].create(
            {
                "name": "Tour SSS Class",
                "code": "/",
                "school_id": school.id,
                "grade_id": grade.id,
            }
        )
        subject = env["school_subject"].create(
            {
                "name": "Tour SSS English",
                "code": "/",
                "grade_ids": [(6, 0, [grade.id])],
            }
        )
        rows = []
        for name, hours in (("Conversation", 2), ("Grammar", 3)):
            sub_subject = env["school_sub_subject"].create(
                {
                    "name": "Tour SSS %s" % name,
                    "code": "/",
                    "subject_id": subject.id,
                }
            )
            rows.append(
                (0, 0, {"sub_subject_id": sub_subject.id, "weekly_hours": hours})
            )
        year = env["school_academic_year"].create(
            {
                "name": "Tour SSS Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "Tour SSS Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
            }
        )
        env["school_homeroom"].create(
            {
                "academic_year_id": year.id,
                "academic_term_id": term.id,
                "school_id": school.id,
                "grade_id": grade.id,
                "grade_class_id": grade_class.id,
            }
        )
        curriculum = (
            env["school_curriculum"]
            .with_user(admin)
            .create(
                {
                    "title": "Tour SSS Curriculum",
                    "school_id": school.id,
                    "academic_year_id": year.id,
                    "grade_id": grade.id,
                    "effective_start": "2026-07-01",
                    "effective_end": "2027-06-30",
                    "effective_weeks": 36,
                    "user_id": admin.id,
                    "line_ids": [
                        (
                            0,
                            0,
                            {
                                "subject_id": subject.id,
                                "grade_id": grade.id,
                                "intracurricular_yearly_hours": 180,
                                "total_class": 1,
                                "sub_subject_ids": rows,
                            },
                        )
                    ],
                }
            )
        )
        # The policy fields guarding each button are computed against the
        # state written by the previous transition, so the cache is
        # dropped before every call.
        for method in ("action_confirm", "action_approve_approval"):
            curriculum.invalidate_cache()
            getattr(curriculum.with_user(admin), method)()
            curriculum.invalidate_cache()
        for number in ("One", "Two"):
            partner = env["res.partner"].create({"name": "Tour SSS Home %s" % number})
            env["hr.employee"].create(
                {
                    "name": "Tour SSS Teacher %s" % number,
                    "company_id": env.ref("base.main_company").id,
                    "address_home_id": partner.id,
                }
            )
        department = env["hr.department"].create({"name": "Tour SSS Dept"})
        env["manpower_planning"].with_user(admin).create(
            {
                "department_id": department.id,
                "school_id": school.id,
                "academic_year_id": year.id,
                "curriculum_ids": [(6, 0, curriculum.ids)],
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
                "user_id": admin.id,
            }
        )

    def test_generate_sub_subject_teaching(self):
        """Run the tour that generates sub subject teaching.

        IK: docs/manpower_planning/30-generate-sub-subject-teaching.md
        """
        self.start_tour(
            "/web",
            "ssi_hr_manpower_planning_school_manpower_planning_generate_sub_subject",
            login="admin",
        )
