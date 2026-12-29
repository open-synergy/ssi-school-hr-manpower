# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ManpowerPlanningTeaching(models.Model):
    # Add the sub subject to the teaching lines of a school manpower
    # planning.

    _name = "manpower_planning_teaching"
    _inherit = "manpower_planning_teaching"

    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        ondelete="restrict",
        domain="[('subject_id', '=', subject_id)]",
        help="Part of the subject planned by this line. It must belong to "
        "the subject. Leave empty when the subject is not divided into "
        "sub subjects.",
    )

    @api.onchange("subject_id")
    def onchange_sub_subject_id(self):
        self.sub_subject_id = False

    def _get_class_duplicate_criteria(self):
        """Limit the duplicate classes to lines of the same sub subject.

        :return: search domain of the other lines of the parent, narrowed
            to the sub subject of this line
        :rtype: list
        """
        result = super()._get_class_duplicate_criteria()
        result.append(("sub_subject_id", "=", self.sub_subject_id.id))
        return result

    @api.constrains(
        "subject_id",
        "grade_class_ids",
        "planning_id",
        "load_basis",
        "sub_subject_id",
    )
    def _check_class_unique(self):
        """Check the duplicate classes also when the sub subject changes.

        :raises ValidationError: when a class is already used by another
            line of the same subject and sub subject
        """
        super()._check_class_unique()

    @api.constrains("subject_id", "sub_subject_id")
    def _check_sub_subject_subject(self):
        """Reject a sub subject of another subject.

        :raises ValidationError: when the sub subject does not belong to
            the subject of the line
        """
        for record in self.sudo():
            if not record._check_sub_subject_subject_condition():
                raise ValidationError(
                    _(
                        """
Context: Create or update a teaching assignment plan line
Database ID: %s
Problem: The sub subject does not belong to the subject of the line
Solution: Select a sub subject of the subject of the line or leave it empty
"""
                    )
                    % (record.id,)
                )

    def _check_sub_subject_subject_condition(self):
        """Tell whether the sub subject belongs to the subject.

        :return: True when there is no sub subject or it belongs to the
            subject of the line
        :rtype: bool
        """
        self.ensure_one()
        sub_subject = self.sub_subject_id
        return not sub_subject or sub_subject.subject_id == self.subject_id
