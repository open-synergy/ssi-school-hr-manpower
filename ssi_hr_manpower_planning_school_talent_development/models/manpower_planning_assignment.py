# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


# Links an additional assignment line to the talent development coaches,
# or to the talent developments without coach, it was imported from.
# Both links are read-only: the import writes them.
class ManpowerPlanningAssignment(models.Model):
    _name = "manpower_planning_assignment"
    _inherit = ["manpower_planning_assignment"]

    talent_development_coach_ids = fields.Many2many(
        string="Talent Development Coaches",
        comodel_name="school_talent_development_coach",
        relation="manpower_planning_assignment_talent_coach_rel",
        column1="assignment_id",
        column2="coach_id",
        copy=False,
        readonly=True,
        help="Coaches of the talent developments this line was imported "
        "from. The coaches of the same program and teacher in different "
        "talent developments of the academic year share one line.",
    )
    talent_development_ids = fields.Many2many(
        string="Talent Developments",
        comodel_name="school_talent_development",
        relation="manpower_planning_assignment_talent_dev_rel",
        column1="assignment_id",
        column2="development_id",
        copy=False,
        readonly=True,
        help="Talent developments without coach this vacant line was " "imported from.",
    )
