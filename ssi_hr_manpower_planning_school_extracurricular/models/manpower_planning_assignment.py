# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


# Links an additional assignment line to the extracurricular offering
# instructors, or to the offerings without instructor, it was imported
# from. Both links are read-only: the import writes them.
class ManpowerPlanningAssignment(models.Model):
    _name = "manpower_planning_assignment"
    _inherit = ["manpower_planning_assignment"]

    extracurricular_instructor_ids = fields.Many2many(
        string="Extracurricular Instructors",
        comodel_name="school_extracurricular_offering_instructor",
        relation="manpower_planning_assignment_xcr_instructor_rel",
        column1="assignment_id",
        column2="instructor_id",
        copy=False,
        readonly=True,
        help="Instructors of the extracurricular offerings this line was "
        "imported from. The instructors of the same extracurricular, "
        "teacher and role in different terms of the academic year share "
        "one line.",
    )
    extracurricular_offering_ids = fields.Many2many(
        string="Extracurricular Offerings",
        comodel_name="school_extracurricular_offering",
        relation="manpower_planning_assignment_xcr_offering_rel",
        column1="assignment_id",
        column2="offering_id",
        copy=False,
        readonly=True,
        help="Extracurricular offerings without instructor this vacant "
        "line was imported from.",
    )
