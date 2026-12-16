# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where the work instruction
# Pre-Condition below is built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiManpowerPlanning(HttpSavepointCase):
    """Tour tests for the talent development import of the planning."""

    @classmethod
    def _run_transition(cls, record, method):
        """Advance a fixture record through one workflow method.

        The policy fields guarding each button are computed against the
        state written by the previous transition, so the cache is
        dropped before every call.

        :param record: the record to advance
        :param method: name of the workflow method, e.g. ``"action_confirm"``
        """
        record.invalidate_cache()
        getattr(record.with_user(cls.admin), method)()
        record.invalidate_cache()

    @classmethod
    def setUpClass(cls):
        """Create a draft school planning and an open talent development.

        The school has the MPP Academic Coaching Type and the talent
        development is On Progress with a teacher as coach and one
        session in the period of the planning, so the import creates one
        coach line.

        The planning gets an explicit ``user_id`` so that the internal
        user record rule cannot hide it from the tour session.
        """
        super().setUpClass()
        env = cls.env
        cls.admin = env.ref("base.user_admin")
        department = env["hr.department"].create({"name": "Tour MPPT Dept"})
        assignment_type = env["manpower_planning_assignment_type"].create(
            {
                "name": "Tour MPPT Coach Type",
                "code": "/",
                "category": "binpres_academic",
                "hour_basis": "week",
                "default_hours": 1,
            }
        )
        grade_type = env["school_grade_type"].create(
            {"name": "Tour MPPT Grade Type", "code": "/", "sequence": 10}
        )
        school = env["school"].create(
            {
                "name": "Tour MPPT School",
                "code": "/",
                "grade_type_id": grade_type.id,
                "manpower_binpres_academic_type_id": assignment_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "Tour MPPT Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        partner = env["res.partner"].create({"name": "Tour MPPT Teacher Home"})
        employee = env["hr.employee"].create(
            {"name": "Tour MPPT Trainer", "address_home_id": partner.id}
        )
        teacher = env["school_teacher"].create(
            {"name": "Tour MPPT Teacher", "code": "/", "employee_id": employee.id}
        )
        contact = env["res.partner"].create({"name": "Tour MPPT Student Contact"})
        student = env["school_student"].create(
            {
                "name": "Tour MPPT Student",
                "code": "TOURMPPTST",
                "contact_id": contact.id,
                "school_id": school.id,
            }
        )
        program = env["school_talent_program"].create(
            {
                "name": "Tour MPPT Program",
                "code": "TOURMPPTPR",
                "school_id": school.id,
                "talent_type": "academic",
                "field_area": "Mathematics olympiad",
            }
        )
        development = env["school_talent_development"].create(
            {
                "program_id": program.id,
                "academic_year_id": year.id,
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "user_id": cls.admin.id,
            }
        )
        env["school_talent_development_coach"].create(
            {"development_id": development.id, "teacher_id": teacher.id}
        )
        env["school_talent_development_participant"].create(
            {"development_id": development.id, "student_id": student.id}
        )
        cls._run_transition(development, "action_confirm")
        cls._run_transition(development, "action_approve_approval")
        env["school_talent_development_session"].create(
            {
                "development_id": development.id,
                "topic": "Tour MPPT Session",
                "date": "2026-08-04",
                "time_start": 14.0,
                "time_end": 16.0,
                "user_id": cls.admin.id,
            }
        )
        cls.planning = (
            env["manpower_planning"]
            .with_user(cls.admin)
            .create(
                {
                    "department_id": department.id,
                    "school_id": school.id,
                    "academic_year_id": year.id,
                    "date_start": "2026-08-03",
                    "date_end": "2026-08-16",
                    "user_id": cls.admin.id,
                }
            )
        )

    def test_import_talent_development(self):
        """Run the import talent development coaches tour.

        IK: docs/manpower_planning/22-import-talent-development.md
        """
        self.start_tour(
            "/web",
            "ssi_hr_manpower_planning_school_talent_development_manpower_planning_import_talent_development",  # noqa: B950
            login="admin",
        )
