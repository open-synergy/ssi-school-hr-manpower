# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


# Links an additional assignment line to the duty roster line it was
# imported from, and keeps the picket lines from being typed by hand.
class ManpowerPlanningAssignment(models.Model):
    _name = "manpower_planning_assignment"
    _inherit = ["manpower_planning_assignment"]

    duty_roster_line_id = fields.Many2one(
        string="Duty Roster Line",
        comodel_name="school_duty_roster_line",
        copy=False,
        readonly=True,
        ondelete="set null",
        help="Line of the school duty roster this picket line was "
        "imported from. A picket line always has one, so the picket hours "
        "stay in line with the duty roster.",
    )

    def _check_picket_roster_line_condition(self):
        """Tell whether a picket line is linked to a duty roster line.

        Extension point: override to allow more lines without a link.
        A line that is not of the picket category is always valid, and
        the context key ``skip_picket_roster_check`` switches the check
        off, for the data of the tests of other modules.

        :return: True when the line is not a picket line, or has a duty
            roster line, or the check is switched off; never raises
        """
        self.ensure_one()
        if self.env.context.get("skip_picket_roster_check"):
            return True
        if self.type_id.category != "picket":
            return True
        return bool(self.duty_roster_line_id)

    @api.constrains("type_id", "duty_roster_line_id")
    def _check_picket_roster_line(self):
        """Reject a picket line that has no duty roster line.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_picket_roster_line_condition():
                error_message = _(
                    """
Context: Create or update an additional assignment plan line
Database ID: %s
Problem: A picket line is not linked to a duty roster line
Solution: Use the Import Duty Roster button of the manpower planning to
add the picket lines, and do not select a picket assignment type by hand
"""
                )
                raise ValidationError(error_message % (record.id,))
