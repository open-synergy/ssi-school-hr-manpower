# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import math

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ManpowerPlanningTeaching(models.Model):
    """
    Detail line of a school manpower planning that plans the teaching of
    one subject on one grade: the classes taught, the weekly hours per
    class, the teacher and the co-teacher. A line without a teacher is
    vacant. A line of load basis Subject Class Group counts groups of
    students who chose the subject instead of classes. A subject that is
    divided into sub subjects is planned with one line per sub subject.
    """

    _name = "manpower_planning_teaching"
    _description = "Teaching Assignment Plan"
    _order = "planning_id, id"

    planning_id = fields.Many2one(
        string="# Manpower Planning",
        comodel_name="manpower_planning",
        required=True,
        ondelete="cascade",
        help="Manpower planning document that owns this teaching line.",
    )
    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        related="planning_id.school_id",
        store=True,
        compute_sudo=True,
        help="School of the manpower planning, copied from the header.",
    )
    job_id = fields.Many2one(
        string="Job Position",
        comodel_name="hr.job",
        compute="_compute_job_id",
        store=True,
        compute_sudo=True,
        help="Job position of the line, taken from the school of the "
        "manpower planning: the special needs teacher job position for "
        "a subject class group chosen by individual students, when the "
        "school has one, otherwise the teacher job position.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        required=True,
        ondelete="restrict",
        help="Subject that is taught. It must be applicable to the grade.",
    )
    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        ondelete="restrict",
        domain="[('subject_id', '=', subject_id)]",
        help="Part of the subject planned by this line. It must belong to "
        "the subject. Leave empty when the subject is not divided into "
        "sub subjects.",
    )
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        required=True,
        ondelete="restrict",
        help="Grade the subject is taught on.",
    )
    grade_class_ids = fields.Many2many(
        string="Classes",
        comodel_name="school_grade_class",
        help="Classes of the grade that are taught. A class can be used "
        "by only one line of the same subject in a planning.",
    )
    weekly_hours = fields.Integer(
        string="Weekly Hours per Class",
        required=True,
        default=1,
        help="Lesson hours per week taught in each class. It must be at " "least 1.",
    )
    load_basis = fields.Selection(
        string="Load Basis",
        selection=[
            ("class", "Class Group"),
            ("group", "Subject Class Group"),
        ],
        required=True,
        default="class",
        help="What the weekly hours are multiplied by: the classes "
        "selected on the line, or the number of subject class groups.",
    )
    student_count = fields.Integer(
        string="Students",
        default=0,
        help="Projected number of students taking the subject. Used by "
        "a Subject Class Group line. It can be overwritten.",
    )
    group_capacity = fields.Integer(
        string="Group Capacity",
        default=0,
        help="Most students of one subject class group. 0 means all the "
        "students are in one group. It cannot be negative.",
    )
    group_count = fields.Integer(
        string="Number of Groups",
        compute="_compute_group_count",
        compute_sudo=True,
        store=True,
        readonly=False,
        help="Students divided by the group capacity, rounded up. It can "
        "be overwritten until the students or the capacity change.",
    )
    study_group_ids = fields.Many2many(
        string="Subject Class Groups",
        comodel_name="school_study_group",
        relation="manpower_planning_teaching_study_group_rel",
        column1="teaching_id",
        column2="study_group_id",
        copy=False,
        help="Subject class groups the teaching assignments of this line "
        "were generated for.",
    )
    total_class = fields.Integer(
        string="Total Classes",
        compute="_compute_total_class",
        compute_sudo=True,
        store=True,
        help="Number of classes selected on this line.",
    )
    total_weekly_hours = fields.Integer(
        string="Total Weekly Hours",
        compute="_compute_total_weekly_hours",
        compute_sudo=True,
        store=True,
        help="Weekly hours per class multiplied by the number of classes, "
        "or by the number of groups for a Subject Class Group line.",
    )
    correction_weekly_hours = fields.Integer(
        string="Correction Hours",
        default=0,
        help="Correction of the Total Weekly Hours. It can be negative. "
        "The Total Weekly Hours stay as calculated; only the Final "
        "Weekly Hours include the correction.",
    )
    final_weekly_hours = fields.Integer(
        string="Final Weekly Hours",
        compute="_compute_final_weekly_hours",
        compute_sudo=True,
        store=True,
        help="Total weekly hours plus the correction hours. Only this "
        "figure is used by the workload and the printed report.",
    )
    employee_id = fields.Many2one(
        string="Teacher",
        comodel_name="hr.employee",
        help="Employee who teaches. Leave empty when the line is vacant.",
    )
    is_vacant = fields.Boolean(
        string="Vacant",
        compute="_compute_is_vacant",
        compute_sudo=True,
        store=True,
        help="Checked automatically when no teacher is selected.",
    )
    co_employee_id = fields.Many2one(
        string="Co-Teacher",
        comodel_name="hr.employee",
        help="Employee who assists the teacher. It must be a different "
        "employee than the teacher.",
    )
    teaching_assignment_line_ids = fields.Many2many(
        string="Teaching Assignment Lines",
        comodel_name="school_teaching_assignment_line",
        relation="manpower_planning_teaching_assignment_line_rel",
        column1="teaching_id",
        column2="assignment_line_id",
        copy=False,
        help="Lines of the school teaching assignment generated from this "
        "plan line. A line with linked lines is locked on the "
        "teacher, the subject, the grade, the classes and the hours; use "
        "the correction hours to adjust the figure.",
    )
    curriculum_line_id = fields.Many2one(
        string="Curriculum Line",
        comodel_name="school_curriculum_line",
        copy=False,
        readonly=True,
        ondelete="set null",
        help="Line of the school curriculum this plan line was generated "
        "from. A generated line is locked on the subject, the grade, the "
        "classes and the hours; use the correction hours to adjust the "
        "figure.",
    )
    notes = fields.Text(
        string="Notes",
        help="Free-form remarks about this teaching line.",
    )

    @api.depends("grade_class_ids")
    def _compute_total_class(self):
        """Count the classes selected on the line."""
        for record in self:
            result = len(record.grade_class_ids)
            record.total_class = result

    @api.depends("weekly_hours", "total_class", "load_basis", "group_count")
    def _compute_total_weekly_hours(self):
        """Multiply the weekly hours by the classes or by the groups."""
        for record in self:
            if record.load_basis == "group":
                result = record.weekly_hours * record.group_count
            else:
                result = record.weekly_hours * record.total_class
            record.total_weekly_hours = result

    @api.depends("student_count", "group_capacity")
    def _compute_group_count(self):
        """Count the groups needed for the students of the line."""
        for record in self:
            if record.student_count <= 0:
                result = 0
            elif record.group_capacity <= 0:
                result = 1
            else:
                result = int(math.ceil(record.student_count / record.group_capacity))
            record.group_count = result

    @api.depends(
        "load_basis",
        "subject_id",
        "grade_id",
        "curriculum_line_id",
        "planning_id.school_id.manpower_teacher_job_id",
        "planning_id.school_id.manpower_special_needs_job_id",
    )
    def _compute_job_id(self):
        """Take the job position of the line from the school."""
        for record in self:
            school = record.planning_id.school_id
            result = school.manpower_teacher_job_id
            if (
                record.load_basis == "group"
                and school.manpower_special_needs_job_id
                and record._get_curriculum_rule().selection_basis == "individual"
            ):
                result = school.manpower_special_needs_job_id
            record.job_id = result

    def _get_curriculum_rule(self):
        """Return the curriculum category rule that applies to the line.

        The rule of the curriculum line the plan line was generated from
        is used; a manual line takes the line of the curriculums of the
        planning with the same subject and grade.

        :return: the ``school_curriculum_category_rule``, empty when
            there is none
        :rtype: recordset
        """
        self.ensure_one()
        line = self.curriculum_line_id
        if not line:
            line = self.planning_id.curriculum_ids.mapped("line_ids").filtered(
                lambda r: r.subject_id == self.subject_id
                and r.grade_id == self.grade_id
            )[:1]
        if not line:
            return self.env["school_curriculum_category_rule"]
        return line._get_category_rule()

    @api.depends("total_weekly_hours", "correction_weekly_hours")
    def _compute_final_weekly_hours(self):
        """Add the correction hours to the total weekly hours."""
        for record in self:
            result = record.total_weekly_hours + record.correction_weekly_hours
            record.final_weekly_hours = result

    @api.depends("employee_id")
    def _compute_is_vacant(self):
        """Flag the line as vacant when no teacher is selected."""
        for record in self:
            result = True
            if record.employee_id:
                result = False
            record.is_vacant = result

    @api.onchange("subject_id")
    def onchange_sub_subject_id(self):
        self.sub_subject_id = False

    @api.constrains("subject_id", "grade_id")
    def _check_subject_grade(self):
        """Reject lines whose subject is not applicable to the grade.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_subject_grade_condition():
                error_message = """
Context: Create or update a teaching assignment plan line
Database ID: %s
Problem: The subject is not applicable to the selected grade
Solution: Select a subject taught on the grade, or add the grade to the
applicable grades of the subject
""" % (
                    record.id,
                )
                raise ValidationError(_(error_message))

    def _check_subject_grade_condition(self):
        """Tell whether the grade is one of the grades of the subject.

        :return: True when valid; never raises
        """
        self.ensure_one()
        return self.grade_id in self.subject_id.grade_ids

    @api.constrains("weekly_hours")
    def _check_weekly_hours(self):
        """Reject lines whose weekly hours per class are lower than one.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_weekly_hours_condition():
                error_message = """
Context: Create or update a teaching assignment plan line
Database ID: %s
Problem: Weekly hours per class must be at least 1
Solution: Set the weekly hours per class to 1 or more
""" % (
                    record.id,
                )
                raise ValidationError(_(error_message))

    def _check_weekly_hours_condition(self):
        """Tell whether the weekly hours per class are at least one.

        Extension point: override to change the minimum hours.

        :return: True when valid; never raises
        """
        self.ensure_one()
        return self.weekly_hours >= 1

    @api.constrains("final_weekly_hours")
    def _check_final_weekly_hours(self):
        """Reject lines whose final weekly hours are negative.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_final_weekly_hours_condition():
                raise ValidationError(
                    _(
                        """
Context: Create or update a teaching assignment plan line
Database ID: %s
Problem: The final weekly hours are lower than zero
Solution: Reduce the negative correction hours so that the final weekly
hours are zero or more
"""
                    )
                    % (record.id,)
                )

    def _check_final_weekly_hours_condition(self):
        """Tell whether the final weekly hours are zero or more.

        :return: True when valid; never raises
        """
        self.ensure_one()
        return self.final_weekly_hours >= 0

    @api.constrains("employee_id", "co_employee_id")
    def _check_co_employee(self):
        """Reject lines where the co-teacher is the teacher.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_co_employee_condition():
                error_message = """
Context: Create or update a teaching assignment plan line
Database ID: %s
Problem: The co-teacher is the same employee as the teacher
Solution: Select another co-teacher or leave the co-teacher empty
""" % (
                    record.id,
                )
                raise ValidationError(_(error_message))

    def _check_co_employee_condition(self):
        """Tell whether the co-teacher differs from the teacher.

        :return: True when valid; never raises
        """
        self.ensure_one()
        if not self.co_employee_id:
            return True
        return self.co_employee_id != self.employee_id

    def _get_class_duplicate_criteria(self):
        """Build the domain of other lines teaching the same classes.

        Extension point: override to widen or narrow the duplicate scope.

        :return: search domain of the lines of the same planning and
            and sub subject that share a class with this line
        """
        self.ensure_one()
        return [
            ("planning_id", "=", self.planning_id.id),
            ("subject_id", "=", self.subject_id.id),
            ("grade_class_ids", "in", self.grade_class_ids.ids),
            ("id", "!=", self.id),
            ("sub_subject_id", "=", self.sub_subject_id.id),
        ]

    @api.constrains("group_capacity")
    def _check_group_capacity(self):
        """Reject lines whose group capacity is negative.

        :raises ValidationError: when the capacity is below zero
        """
        for record in self.sudo():
            if record.group_capacity < 0:
                error_message = (
                    _(
                        """
Context: Create or update a teaching assignment plan line
Database ID: %s
Problem: The group capacity is lower than zero
Solution: Set the group capacity to 0 or more
"""
                    )
                    % (record.id,)
                )
                raise ValidationError(error_message)

    @api.constrains(
        "subject_id",
        "grade_class_ids",
        "planning_id",
        "load_basis",
        "sub_subject_id",
    )
    def _check_class_unique(self):
        """Reject a class used by two lines of one subject in a planning.

        Lines of different sub subjects of the subject may share a class.

        :raises ValidationError: when the condition method returns False
        """
        for record in self.sudo():
            if not record._check_class_unique_condition():
                error_message = """
Context: Create or update a teaching assignment plan line
Database ID: %s
Problem: A class is already used by another line of the same subject in
this planning
Solution: Remove the class from this line or from the other line
""" % (
                    record.id,
                )
                raise ValidationError(_(error_message))

    def _check_class_unique_condition(self):
        """Tell whether no class is shared with another line of the subject.

        A Subject Class Group line does not use classes, so it is always
        valid.

        :return: True when valid; never raises
        """
        self.ensure_one()
        if self.load_basis == "group" or not self.grade_class_ids:
            return True
        criteria = self._get_class_duplicate_criteria()
        return self.search_count(criteria) == 0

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
