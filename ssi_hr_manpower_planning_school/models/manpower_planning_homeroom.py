# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ManpowerPlanningHomeroom(models.Model):
    """
    Detail line of a school manpower planning that plans the homeroom
    teacher of one class in one academic term. A line without an
    employee is vacant. The homeroom field links the plan to the school
    homeroom it was applied to, and the status compares the plan with
    the teacher of that homeroom.
    """

    _name = "manpower_planning_homeroom"
    _description = "Homeroom Teacher Plan"
    _order = "planning_id, academic_term_id, grade_class_id"
    _rec_name = "planning_id"

    planning_id = fields.Many2one(
        string="# Manpower Planning",
        comodel_name="manpower_planning",
        required=True,
        ondelete="cascade",
        help="Manpower planning document that owns this homeroom line.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="restrict",
        help="Semester the homeroom teacher is planned for. It must be "
        "a term of the academic year of the planning.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="restrict",
        help="Grade of the class.",
    )
    grade_class_id = fields.Many2one(
        string="Class",
        comodel_name="school_grade_class",
        required=True,
        ondelete="restrict",
        help="Class the homeroom teacher is planned for. Selecting it "
        "fills the grade.",
    )
    employee_id = fields.Many2one(
        string="Employee",
        comodel_name="hr.employee",
        help="Employee planned as homeroom teacher. Leave empty when "
        "the line is vacant.",
    )
    is_vacant = fields.Boolean(
        string="Vacant",
        compute="_compute_is_vacant",
        compute_sudo=True,
        store=True,
        help="Checked automatically when no employee is selected.",
    )
    hours = fields.Integer(
        string="Hours",
        help="Weekly hours of the homeroom teacher of the class. Filled "
        "with the default hours of the homeroom teacher type of the "
        "school and can be changed.",
    )
    homeroom_id = fields.Many2one(
        string="Homeroom",
        comodel_name="school_homeroom",
        readonly=True,
        copy=False,
        ondelete="set null",
        help="School homeroom this plan line was applied to. It is "
        "empty until the plan is applied.",
    )
    realization_employee_id = fields.Many2one(
        string="Actual Teacher",
        comodel_name="hr.employee",
        related="homeroom_id.teacher_id.employee_id",
        compute_sudo=True,
        help="Employee who is the homeroom teacher of the linked " "homeroom.",
    )
    homeroom_status = fields.Selection(
        string="Status",
        selection=[
            ("vacant", "Vacant Plan"),
            ("not_applied", "Not Applied"),
            ("match", "Match"),
            ("teacher_changed", "Teacher Changed"),
        ],
        compute="_compute_homeroom_status",
        compute_sudo=True,
        help="Vacant Plan: no employee is planned. Not Applied: the "
        "plan is not linked to a homeroom yet. Match: the homeroom "
        "teacher is the planned employee. Teacher Changed: the homeroom "
        "has another teacher than the planned employee.",
    )

    @api.depends("employee_id")
    def _compute_is_vacant(self):
        """Flag the line as vacant when no employee is selected."""
        for record in self:
            result = True
            if record.employee_id:
                result = False
            record.is_vacant = result

    @api.depends(
        "employee_id",
        "homeroom_id",
        "homeroom_id.teacher_id",
        "homeroom_id.teacher_id.employee_id",
    )
    def _compute_homeroom_status(self):
        """Compare the planned employee with the homeroom teacher.

        The first rule that fits wins: no employee gives Vacant Plan,
        no linked homeroom gives Not Applied, the same employee gives
        Match, any other gives Teacher Changed.
        """
        for record in self:
            result = "teacher_changed"
            if not record.employee_id:
                result = "vacant"
            elif not record.homeroom_id:
                result = "not_applied"
            elif record.realization_employee_id == record.employee_id:
                result = "match"
            record.homeroom_status = result

    def _get_duplicate_criteria(self):
        """Build the domain of other lines of the same class and term.

        Extension point: override to widen or narrow the duplicate scope.

        :return: search domain of the lines of the same planning, term
            and class
        """
        self.ensure_one()
        return [
            ("planning_id", "=", self.planning_id.id),
            ("academic_term_id", "=", self.academic_term_id.id),
            ("grade_class_id", "=", self.grade_class_id.id),
            ("id", "!=", self.id),
        ]

    @api.constrains("planning_id", "academic_term_id", "grade_class_id")
    def _check_unique(self):
        """Reject a second line of one class and term in a planning.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_unique_condition():
                raise ValidationError(
                    _(
                        """
Context: Create or update a homeroom teacher plan line
Database ID: %s
Problem: The class already has a homeroom line for the same term in
this planning
Solution: Edit the existing line, or select another class or term
"""
                    )
                    % (record.id,)
                )

    def _check_unique_condition(self):
        """Tell whether no other line has the same class and term.

        :return: True when valid; never raises
        """
        self.ensure_one()
        return self.search_count(self._get_duplicate_criteria()) == 0

    @api.constrains("planning_id", "academic_term_id")
    def _check_academic_term(self):
        """Reject a term that is not of the academic year of the planning.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_academic_term_condition():
                raise ValidationError(
                    _(
                        """
Context: Create or update a homeroom teacher plan line
Database ID: %s
Problem: The term is not a term of the academic year of the planning
Solution: Select a term of the academic year of the manpower planning
"""
                    )
                    % (record.id,)
                )

    def _check_academic_term_condition(self):
        """Tell whether the term belongs to the planning academic year.

        :return: True when valid; never raises
        """
        self.ensure_one()
        return self.academic_term_id.year_id == self.planning_id.academic_year_id

    @api.onchange("grade_class_id")
    def onchange_grade_id(self):
        """Fill the grade with the grade of the selected class."""
        self.grade_id = False
        if self.grade_class_id:
            self.grade_id = self.grade_class_id.grade_id

    @api.onchange("grade_class_id")
    def onchange_hours(self):
        """Fill the hours with the default hours of the homeroom type."""
        self.hours = 0
        homeroom_type = self.planning_id.school_id.manpower_homeroom_type_id
        if self.grade_class_id and homeroom_type:
            self.hours = homeroom_type.default_hours
