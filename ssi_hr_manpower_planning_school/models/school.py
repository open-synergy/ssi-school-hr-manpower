# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


# Extends the school with the settings of the manpower planning: the
# job position of the teachers and the assignment type each source of
# the teaching import uses. The imports read these settings, so the
# type is chosen once per school.
class School(models.Model):
    _name = "school"
    _inherit = ["school"]

    manpower_teacher_job_id = fields.Many2one(
        string="MPP Teacher Job Position",
        comodel_name="hr.job",
        domain="[('is_teacher', '=', True)]",
        ondelete="restrict",
        help="Job position of the teachers of this school. The teaching "
        "lines of a manpower planning of the school carry it, so the "
        "teaching rows of the summary have a job position.",
    )
    manpower_special_needs_job_id = fields.Many2one(
        string="MPP Special Needs Teacher Job Position",
        comodel_name="hr.job",
        domain="[('is_teacher', '=', True)]",
        ondelete="restrict",
        help="Job position of the teachers of subject class groups that "
        "individual students take. When empty, the teacher job position "
        "is used.",
    )
    manpower_homeroom_type_id = fields.Many2one(
        string="MPP Homeroom Teacher Type",
        comodel_name="manpower_planning_assignment_type",
        domain="[('category', '=', 'additional'), ('hour_basis', '=', 'week')]",
        ondelete="restrict",
        help="Assignment type of the homeroom teacher. It gives the "
        "hours and the job position of the homeroom teacher plan "
        "lines.",
    )
    manpower_picket_type_id = fields.Many2one(
        string="MPP Picket Type",
        comodel_name="manpower_planning_assignment_type",
        domain="[('category', '=', 'picket'), ('hour_basis', '=', 'week')]",
        ondelete="restrict",
        help="Assignment type of the picket duty. It is used by the "
        "import of the duty roster. The category must be picket and the "
        "hours are counted per week.",
    )
    manpower_extracurricular_type_id = fields.Many2one(
        string="MPP Extracurricular Type",
        comodel_name="manpower_planning_assignment_type",
        domain="[('category', '=', 'extracurricular'), " "('hour_basis', '=', 'week')]",
        ondelete="restrict",
        help="Assignment type of the extracurricular coach. It is used "
        "by the import of the extracurricular. The category must be "
        "extracurricular coach and the hours are counted per week.",
    )
    manpower_binpres_academic_type_id = fields.Many2one(
        string="MPP Academic Coaching Type",
        comodel_name="manpower_planning_assignment_type",
        domain="[('category', '=', 'binpres_academic'), "
        "('hour_basis', '=', 'week')]",
        ondelete="restrict",
        help="Assignment type of the academic achievement coaching. It "
        "is used by the import of the achievement coaching. The category "
        "must be academic achievement coaching and the hours are counted "
        "per week.",
    )
    manpower_binpres_non_academic_type_id = fields.Many2one(
        string="MPP Non-Academic Coaching Type",
        comodel_name="manpower_planning_assignment_type",
        domain="[('category', '=', 'binpres_non_academic'), "
        "('hour_basis', '=', 'week')]",
        ondelete="restrict",
        help="Assignment type of the non-academic achievement coaching. "
        "It is used by the import of the achievement coaching. The "
        "category must be non-academic achievement coaching and the "
        "hours are counted per week.",
    )

    def _get_manpower_type_categories(self):
        """Map each assignment type setting to its required category.

        Extension point: override to add or change a setting.

        :return: dict of the field name to the category the selected
            assignment type must have
        :rtype: dict
        """
        self.ensure_one()
        return {
            "manpower_homeroom_type_id": "additional",
            "manpower_picket_type_id": "picket",
            "manpower_extracurricular_type_id": "extracurricular",
            "manpower_binpres_academic_type_id": "binpres_academic",
            "manpower_binpres_non_academic_type_id": "binpres_non_academic",
        }

    def _check_manpower_type_condition(self, field_name):
        """Tell whether the type of a setting fits the setting.

        :param str field_name: name of the assignment type setting
        :return: True when the setting is empty, or the selected type
            has the required category and counts its hours per week;
            never raises
        """
        self.ensure_one()
        assignment_type = self[field_name]
        if not assignment_type:
            return True
        category = self._get_manpower_type_categories()[field_name]
        return assignment_type.category == category and (
            assignment_type.hour_basis == "week"
        )

    @api.constrains(
        "manpower_homeroom_type_id",
        "manpower_picket_type_id",
        "manpower_extracurricular_type_id",
        "manpower_binpres_academic_type_id",
        "manpower_binpres_non_academic_type_id",
    )
    def _check_manpower_assignment_types(self):
        """Reject an assignment type of a wrong category or hour basis.

        :raises ValidationError: when the condition method returns
            False for a setting
        """
        for record in self.sudo():
            for field_name in record._get_manpower_type_categories():
                if not record._check_manpower_type_condition(field_name):
                    error_message = (
                        _(
                            """
Context: Save school
Database ID: %s
Problem: The assignment type of %s has a wrong category or hour basis
Solution: Select a type of the required category counted per week
"""
                        )
                        % (
                            record.id,
                            record._fields[field_name].string,
                        )
                    )
                    raise ValidationError(error_message)

    def _check_manpower_teacher_job_condition(self):
        """Tell whether the teacher job position is a teacher job.

        :return: True when the setting is empty or the job position is
            flagged as teacher; never raises
        """
        self.ensure_one()
        if not self.manpower_teacher_job_id:
            return True
        return self.manpower_teacher_job_id.is_teacher

    @api.constrains("manpower_teacher_job_id")
    def _check_manpower_teacher_job(self):
        """Reject a teacher job position that is not a teacher job.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_manpower_teacher_job_condition():
                error_message = (
                    _(
                        """
Context: Save school
Database ID: %s
Problem: The MPP teacher job position is not a teacher job position
Solution: Select a job position of a teacher job family
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    def _check_manpower_special_needs_job_condition(self):
        """Tell whether the special needs job position is a teacher job.

        :return: True when the setting is empty or the job position is
            flagged as teacher; never raises
        """
        self.ensure_one()
        if not self.manpower_special_needs_job_id:
            return True
        return self.manpower_special_needs_job_id.is_teacher

    @api.constrains("manpower_special_needs_job_id")
    def _check_manpower_special_needs_job(self):
        """Reject a special needs job position that is not a teacher job.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_manpower_special_needs_job_condition():
                error_message = (
                    _(
                        """
Context: Save school
Database ID: %s
Problem: The MPP special needs job position is not a teacher job position
Solution: Select a job position of a teacher job family
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)
