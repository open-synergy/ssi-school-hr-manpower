# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

# HttpSavepointCase -- NOT HttpCase. In 14.0 only SavepointCase prepares
# ``cls.env`` in ``setUpClass``, which is where the work instruction
# Pre-Condition below is built.
from odoo.tests import HttpSavepointCase, tagged


@tagged("post_install", "-at_install")
class TestUiManpowerPlanning(HttpSavepointCase):
    """Tour tests for the extracurricular import of the school planning."""

    @classmethod
    def setUpClass(cls):
        """Create a draft school planning and an open offering.

        The school has the MPP Extracurricular Type and the offering is
        On Progress with a head instructor and one session in the period
        of the planning, so the import creates one coach line.

        The planning gets an explicit ``user_id`` so that the internal
        user record rule cannot hide it from the tour session.
        """
        super().setUpClass()
        env = cls.env
        admin = env.ref("base.user_admin")
        department = env["hr.department"].create({"name": "Tour MPPX Dept"})
        assignment_type = env["manpower_planning_assignment_type"].create(
            {
                "name": "Tour MPPX Coach Type",
                "code": "/",
                "category": "extracurricular",
                "hour_basis": "week",
                "default_hours": 1,
            }
        )
        grade_type = env["school_grade_type"].create(
            {"name": "Tour MPPX Grade Type", "code": "/", "sequence": 10}
        )
        school = env["school"].create(
            {
                "name": "Tour MPPX School",
                "code": "/",
                "grade_type_id": grade_type.id,
                "manpower_extracurricular_type_id": assignment_type.id,
            }
        )
        year = env["school_academic_year"].create(
            {
                "name": "Tour MPPX Year",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2027-06-30",
            }
        )
        term = env["school_academic_term"].create(
            {
                "name": "Tour MPPX Term",
                "code": "/",
                "date_start": "2026-07-01",
                "date_end": "2026-12-31",
                "year_id": year.id,
            }
        )
        category = env["school_extracurricular_category"].create(
            {"name": "Tour MPPX Category", "code": "/"}
        )
        extracurricular = env["school_extracurricular"].create(
            {
                "name": "Tour MPPX Futsal",
                "code": "/",
                "category_id": category.id,
                "school_id": school.id,
            }
        )
        partner = env["res.partner"].create({"name": "Tour MPPX Teacher Home"})
        employee = env["hr.employee"].create(
            {"name": "Tour MPPX Coach", "address_home_id": partner.id}
        )
        teacher = env["school_teacher"].create(
            {"name": "Tour MPPX Teacher", "code": "/", "employee_id": employee.id}
        )
        product = env["product.product"].create({"name": "Tour MPPX Fee"})
        offering = (
            env["school_extracurricular_offering"]
            .with_user(admin)
            .create(
                {
                    "extracurricular_id": extracurricular.id,
                    "academic_year_id": year.id,
                    "academic_term_id": term.id,
                    "teacher_id": teacher.id,
                    "date_start": "2026-07-01",
                    "date_end": "2026-12-31",
                    "product_id": product.id,
                    "price_unit": 150000.0,
                    "user_id": admin.id,
                }
            )
        )
        env["school_extracurricular_offering_instructor"].create(
            {"offering_id": offering.id, "role": "head", "teacher_id": teacher.id}
        )
        env["school_extracurricular_session"].create(
            {
                "offering_id": offering.id,
                "teacher_id": teacher.id,
                "date": "2026-08-04",
                "time_start": 14.0,
                "time_end": 16.0,
            }
        )
        # The policy fields guarding each button are computed against the
        # state written by the previous transition, so the cache is
        # dropped before every call.
        for method in ("action_confirm", "action_approve_approval"):
            offering.invalidate_cache()
            getattr(offering.with_user(admin), method)()
            offering.invalidate_cache()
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

    def test_import_extracurricular(self):
        """Run the import extracurricular coaches tour.

        IK: docs/manpower_planning/21-import-extracurricular.md
        """
        self.start_tour(
            "/web",
            "ssi_hr_manpower_planning_school_extracurricular_manpower_planning_import_extracurricular",  # noqa: B950
            login="admin",
        )
