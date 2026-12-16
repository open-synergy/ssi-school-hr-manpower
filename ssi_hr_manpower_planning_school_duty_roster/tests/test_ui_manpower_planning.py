# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where the work instruction
# Pre-Condition below is built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiManpowerPlanning(HttpSavepointCase):
    """Tour tests for the duty roster import of the school planning."""

    @classmethod
    def setUpClass(cls):
        """Create a draft school planning and a duty roster with a line.

        The school has the MPP Picket Type and its duty roster has one
        line of an employee with three duty days per week, so the
        import creates one picket line.

        The planning gets an explicit ``user_id`` so that the internal
        user record rule cannot hide it from the tour session.
        """
        super().setUpClass()
        env = cls.env
        admin = env.ref("base.user_admin")
        department = env["hr.department"].create({"name": "Tour MPPD Dept"})
        assignment_type = env["manpower_planning_assignment_type"].create(
            {
                "name": "Tour MPPD Picket Type",
                "code": "/",
                "category": "picket",
                "hour_basis": "week",
                "default_hours": 1,
            }
        )
        grade_type = env["school_grade_type"].create(
            {"name": "Tour MPPD Grade Type", "code": "/", "sequence": 10}
        )
        school = env["school"].create(
            {
                "name": "Tour MPPD School",
                "code": "/",
                "grade_type_id": grade_type.id,
                "manpower_picket_type_id": assignment_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "Tour MPPD Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        employee = env["hr.employee"].create({"name": "Tour MPPD Employee"})
        position = env["school_duty_position"].create(
            {"name": "Tour MPPD Position", "code": "/", "school_id": school.id}
        )
        roster = (
            env["school_duty_roster"]
            .with_user(admin)
            .create(
                {
                    "school_id": school.id,
                    "academic_year_id": year.id,
                    "date_start": "2026-07-01",
                    "date_end": "2027-06-30",
                    "user_id": admin.id,
                }
            )
        )
        env["school_duty_roster_line"].create(
            {
                "roster_id": roster.id,
                "position_id": position.id,
                "employee_id": employee.id,
                "daily_hours": 2,
                "weekly_duty_days": 3,
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        cls.planning = (
            env["manpower_planning"]
            .with_user(admin)
            .create(
                {
                    "department_id": department.id,
                    "school_id": school.id,
                    "academic_year_id": year.id,
                    "date_start": "2026-08-03",
                    "date_end": "2026-08-16",
                    "user_id": admin.id,
                }
            )
        )

    def test_import_duty_roster(self):
        """Run the import duty roster tour.

        IK: docs/manpower_planning/20-import-duty-roster.md
        """
        self.start_tour(
            "/web",
            "ssi_hr_manpower_planning_school_duty_roster_manpower_planning_import_duty_roster",  # noqa: B950
            login="admin",
        )
