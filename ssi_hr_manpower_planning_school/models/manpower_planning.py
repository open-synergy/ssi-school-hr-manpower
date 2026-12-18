# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from collections import OrderedDict

from odoo import _, api, fields, models
from odoo.exceptions import UserError


# Extends the manpower planning of ``ssi_hr_manpower_planning`` with the
# school context (school unit, academic year, school curriculum), the teaching
# assignment plan per subject and class, the additional assignments and
# the workload recap per employee. Every new field is optional, so a
# planning without school data keeps working as before.
class ManpowerPlanning(models.Model):
    _name = "manpower_planning"
    _inherit = ["manpower_planning"]

    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        readonly=True,
        states={"draft": [("readonly", False)]},
        ondelete="restrict",
        help="School unit this manpower planning is made for. Optional.",
    )
    school_branch_id = fields.Many2one(
        string="School Branch",
        comodel_name="school_branch",
        related="school_id.branch_id",
        store=True,
        compute_sudo=True,
        help="Branch of the selected school, copied from the school.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        readonly=True,
        states={"draft": [("readonly", False)]},
        ondelete="restrict",
        help="Academic year this manpower planning is made for. "
        "Selecting it fills the planning period.",
    )
    curriculum_id = fields.Many2one(
        string="Curriculum",
        comodel_name="school_curriculum",
        readonly=True,
        states={"draft": [("readonly", False)]},
        ondelete="restrict",
        domain="[('school_id', '=', school_id), ('state', '=', 'open')]",
        help="School curriculum this manpower planning follows. It is "
        "filled with the open curriculum of the school and can be "
        "emptied. Optional.",
    )
    teaching_ids = fields.One2many(
        string="Teaching Assignments",
        comodel_name="manpower_planning_teaching",
        inverse_name="planning_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=True,
        help="Teaching assignment plan per subject, grade and class.",
    )
    assignment_ids = fields.One2many(
        string="Additional Assignments",
        comodel_name="manpower_planning_assignment",
        inverse_name="planning_id",
        readonly=True,
        states={"draft": [("readonly", False)]},
        copy=True,
        help="Structural, additional duty, non-teacher, picket, coaching "
        "and extracurricular coach assignments.",
    )
    workload_ids = fields.One2many(
        string="Workloads",
        comodel_name="manpower_planning_workload",
        inverse_name="planning_id",
        readonly=True,
        help="Teaching and additional hours recap per employee.",
    )
    teaching_realization_count = fields.Integer(
        string="Teaching Realization Count",
        compute="_compute_teaching_realization_count",
        compute_sudo=True,
        help="Number of teaching realization rows of this planning whose "
        "status is not Match.",
    )
    teacher_realization_count = fields.Integer(
        string="Teacher Realization Count",
        compute="_compute_teacher_realization_count",
        compute_sudo=True,
        help="Number of teacher realization rows of this planning, one "
        "per employee and academic term.",
    )
    subject_realization_count = fields.Integer(
        string="Subject Realization Count",
        compute="_compute_subject_realization_count",
        compute_sudo=True,
        help="Number of subject realization rows of this planning, one "
        "per subject and academic term.",
    )
    subject_need_ids = fields.One2many(
        string="Subject Needs",
        comodel_name="manpower_planning_subject_need",
        inverse_name="planning_id",
        readonly=True,
        help="Teacher need recap per subject.",
    )

    quantity_needed = fields.Integer(
        help="Total manpower needed, the sum of all formation lines and "
        "of all teaching and additional assignment lines. A co-teacher "
        "is not counted as a position.",
    )

    @api.depends(
        "teaching_ids",
        "teaching_ids.employee_id",
        "assignment_ids",
        "assignment_ids.employee_id",
    )
    def _compute_quantity_needed(self):
        """Add the school positions to the manpower needed.

        Every teaching line and every additional assignment line is one
        position, the same rule as ``_get_source_queries`` of the
        summary. A co-teacher is not a position. The formation part is
        computed by the parent.
        """
        super()._compute_quantity_needed()
        for record in self:
            result = record.quantity_needed
            result += len(record.teaching_ids)
            result += len(record.assignment_ids)
            record.quantity_needed = result

    @api.depends(
        "teaching_ids",
        "teaching_ids.employee_id",
        "assignment_ids",
        "assignment_ids.employee_id",
    )
    def _compute_quantity_filled(self):
        """Add the filled school positions to the manpower filled.

        A teaching line or an additional assignment line is filled when
        it has an employee, the same rule as ``_get_source_queries`` of
        the summary. A co-teacher is not a position. The formation part
        is computed by the parent.
        """
        super()._compute_quantity_filled()
        for record in self:
            result = record.quantity_filled
            result += len(record.teaching_ids.filtered("employee_id"))
            result += len(record.assignment_ids.filtered("employee_id"))
            record.quantity_filled = result

    @api.depends(
        "school_id",
        "academic_year_id",
        "teaching_ids",
        "teaching_ids.employee_id",
        "teaching_ids.grade_class_ids",
        "teaching_ids.weekly_hours",
    )
    def _compute_teaching_realization_count(self):
        """Count the teaching realization rows that are not a match.

        The rows come from the SQL view that compares the plan with the
        teaching assignments, so the count is read from the view and is
        not stored. A planning that is not saved yet matches no row.
        """
        Realization = self.env["manpower_planning_teaching_realization"]
        for record in self:
            result = Realization.search_count(
                record._get_teaching_realization_criteria()
            )
            record.teaching_realization_count = result

    def _get_teaching_realization_criteria(self):
        """Return the domain of the rows that are not a match.

        :return: domain on the teaching realization view limited to this
            planning and to the rows whose status is not Match
        """
        self.ensure_one()
        return [
            ("planning_id", "=", self._origin.id),
            ("realization_state", "!=", "match"),
        ]

    @api.depends(
        "school_id",
        "academic_year_id",
        "teaching_ids",
        "teaching_ids.employee_id",
        "teaching_ids.weekly_hours",
        "assignment_ids",
        "assignment_ids.employee_id",
        "assignment_ids.final_hours",
    )
    def _compute_teacher_realization_count(self):
        """Count the teacher realization rows of the planning.

        The rows come from the SQL view that recaps the hours per
        employee and term, so the count is read from the view and is
        not stored. A planning that is not saved yet matches no row.
        """
        Realization = self.env["manpower_planning_teacher_realization"]
        for record in self:
            result = Realization.search_count(
                record._get_teacher_realization_criteria()
            )
            record.teacher_realization_count = result

    def _get_teacher_realization_criteria(self):
        """Return the domain of the teacher realization rows.

        :return: domain on the teacher realization view limited to this
            planning
        """
        self.ensure_one()
        return [("planning_id", "=", self._origin.id)]

    @api.depends(
        "school_id",
        "academic_year_id",
        "teaching_ids",
        "teaching_ids.subject_id",
        "teaching_ids.weekly_hours",
    )
    def _compute_subject_realization_count(self):
        """Count the subject realization rows of the planning.

        The rows come from the SQL view that recaps the teacher need
        per subject and term, so the count is read from the view and is
        not stored. A planning that is not saved yet matches no row.
        """
        Realization = self.env["manpower_planning_subject_realization"]
        for record in self:
            result = Realization.search_count(
                record._get_subject_realization_criteria()
            )
            record.subject_realization_count = result

    def _get_subject_realization_criteria(self):
        """Return the domain of the subject realization rows.

        :return: domain on the subject realization view limited to this
            planning
        """
        self.ensure_one()
        return [("planning_id", "=", self._origin.id)]

    @api.onchange("academic_year_id")
    def onchange_date_start(self):
        self.date_start = False
        if self.academic_year_id:
            self.date_start = self.academic_year_id.date_start

    @api.onchange("academic_year_id")
    def onchange_date_end(self):
        self.date_end = False
        if self.academic_year_id:
            self.date_end = self.academic_year_id.date_end

    @api.onchange("school_id")
    def onchange_curriculum_id(self):
        """Fill the curriculum with the open curriculum of the school.

        The curriculum is emptied when the school has no open curriculum
        or when the school is cleared.
        """
        self.curriculum_id = False
        if self.school_id:
            curriculum = self.env["school_curriculum"].search(
                self._get_curriculum_criteria(), limit=1
            )
            self.curriculum_id = curriculum

    def _get_curriculum_criteria(self):
        """Build the domain of the curriculum a school planning follows.

        Extension point: override to narrow or widen the choice.

        :return: search domain of the open curriculum of the school
        """
        self.ensure_one()
        return [
            ("school_id", "=", self.school_id.id),
            ("state", "=", "open"),
        ]

    def action_generate_teaching_assignment(self):
        """Open the wizard that generates teaching assignments.

        Triggered by the **Generate Teaching Assignment** button of a
        done planning that has a school and an academic year.

        :return: an ``ir.actions.act_window`` dict opening the wizard
        """
        for record in self.sudo():
            result = record._generate_teaching_assignment()
        return result

    def _generate_teaching_assignment(self):
        """Build the action that opens the generate wizard.

        The wizard creates nothing until it is confirmed, so this method
        writes nothing itself.

        :return: an ``ir.actions.act_window`` dict opening the wizard
        """
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": _("Generate Teaching Assignment"),
            "res_model": "generate_teaching_assignment",
            "view_mode": "form",
            "target": "new",
            "context": {"default_planning_id": self.id},
        }

    def _get_teacher(self, employee):
        """Find the school teacher of an employee.

        Extension point: override to change how the teacher is found.

        :param employee: an ``hr.employee`` record
        :return: the ``school_teacher`` record of the employee, empty
            when the employee has no teacher record
        """
        self.ensure_one()
        return (
            self.env["school_teacher"]
            .sudo()
            .search([("employee_id", "=", employee.id)], limit=1)
        )

    def _prepare_teacher_data(self, employee):
        """Build the values of a school teacher made from an employee.

        The code is ``/``, which the duplicate check of the master data
        lets through; the administrator fills it in later.

        Extension point: override to carry extra fields.

        :param employee: an ``hr.employee`` record
        :return: dict of ``school_teacher`` values
        """
        self.ensure_one()
        return {
            "name": employee.name,
            "code": "/",
            "employee_id": employee.id,
        }

    def action_generate_teaching_from_curriculum(self):
        """Add teaching lines from the lines of the curriculum.

        Triggered by the **Generate from Curriculum** button of a draft
        planning that has a curriculum. Subjects of a grade that already
        have a teaching line are kept as they are, so the button can be
        clicked again safely. Curriculum lines of 0 JP are skipped.

        :return: nothing; the new lines appear on the Teaching tab
        """
        for record in self.sudo():
            record._generate_teaching_from_curriculum()

    def _generate_teaching_from_curriculum(self):
        """Create one teaching line per curriculum line of the planning.

        The line takes the subject, the grade and the weekly hours of the
        curriculum line, and the classes of the school with that grade.
        The teacher is left empty, so the new line is vacant. A subject
        and grade that already has a teaching line is skipped, and so is
        a grade without a class in the school and a curriculum line
        without weekly hours (0 JP). Existing lines are never changed or
        removed.

        :raises UserError: when the planning is not a draft or has no
            curriculum
        """
        self.ensure_one()
        if not self._check_generate_teaching_condition():
            error_message = """
Context: Generate teaching lines from the curriculum
Database ID: %s
Problem: Manpower planning is not in draft or has no curriculum
Solution: Select a curriculum on a draft manpower planning before the
generation
""" % (
                self.id,
            )
            raise UserError(_(error_message))
        class_model = self.env["school_grade_class"]
        teaching_model = self.env["manpower_planning_teaching"]
        done = {(x.subject_id.id, x.grade_id.id) for x in self.teaching_ids}
        for line in self.curriculum_id.line_ids:
            if not self._check_generate_teaching_line_condition(line):
                continue
            key = (line.subject_id.id, line.grade_id.id)
            if key in done:
                continue
            grade_classes = class_model.search(
                self._get_curriculum_class_criteria(line)
            )
            if not grade_classes:
                continue
            teaching_model.create(
                self._prepare_teaching_from_curriculum_data(line, grade_classes)
            )
            done.add(key)

    def _check_generate_teaching_condition(self):
        """Tell whether the planning is a draft with a curriculum.

        :return: True when the planning is in draft and has a
            curriculum; never raises
        """
        self.ensure_one()
        return self.state == "draft" and bool(self.curriculum_id)

    def _check_generate_teaching_line_condition(self, line):
        """Tell whether a curriculum line gets a teaching line.

        Extension point: override to skip more curriculum lines.

        :param line: a ``school_curriculum_line`` record
        :return: True when the curriculum line has weekly hours; a line
            of 0 JP, such as guidance counseling, gives False
        """
        self.ensure_one()
        return line.weekly_hours > 0

    def _get_curriculum_class_criteria(self, line):
        """Build the domain of the classes taught for a curriculum line.

        Extension point: override to narrow or widen the classes.

        :param line: a ``school_curriculum_line`` record
        :return: search domain of the classes of the planning school
            that have the grade of the curriculum line
        """
        self.ensure_one()
        return [
            ("school_id", "=", self.school_id.id),
            ("grade_id", "=", line.grade_id.id),
        ]

    def _prepare_teaching_from_curriculum_data(self, line, grade_classes):
        """Build the values of the teaching line of a curriculum line.

        Extension point: override to carry extra fields into the line.

        :param line: the source ``school_curriculum_line`` record
        :param grade_classes: the ``school_grade_class`` records taught
        :return: dict of ``manpower_planning_teaching`` values
        """
        self.ensure_one()
        return {
            "planning_id": self.id,
            "subject_id": line.subject_id.id,
            "grade_id": line.grade_id.id,
            "grade_class_ids": [(6, 0, grade_classes.ids)],
            "weekly_hours": line.weekly_hours,
            "curriculum_line_id": line.id,
        }

    def action_import_homeroom(self):
        """Add assignment lines for the homeroom teachers of the year.

        Triggered by the **Import Homeroom Teachers** button of a draft
        planning that has a school. One line is created per class and
        homeroom teacher of the academic year of the planning, so a
        class that has a homeroom in each term gets one line, not two.
        Importing again adds no duplicate line.

        :return: nothing; the new lines appear on the Additional
            Assignments tab
        """
        for record in self.sudo():
            record._import_homeroom()

    def _import_homeroom(self):
        """Create or complete the homeroom teacher lines of the planning.

        The open homerooms of the school and of the academic year that
        no line of the planning links yet are grouped by class and
        teacher employee. A group whose key already belongs to an
        imported homeroom line is added to that line; any other group
        gets a new line locked on the teacher and the hours. A homeroom
        without a teacher, or with a teacher without an employee, gives
        a vacant line. Existing lines are never changed except for the
        homerooms linked to them.

        :raises UserError: when the planning is not a draft with a
            school and an academic year, or the school has no homeroom
            teacher assignment type
        """
        self.ensure_one()
        if not self._check_import_homeroom_condition():
            error_message = _(
                """
Context: Import homeroom teachers
Database ID: %s
Problem: Manpower planning is not in draft, has no school or academic
year, or the school has no homeroom teacher assignment type
Solution: Select a school and an academic year on a draft manpower
planning, and set the MPP Homeroom Teacher Type on the school before
the import
"""
            )
            raise UserError(error_message % (self.id,))
        linked = self.assignment_ids.mapped("homeroom_ids")
        homerooms = self.env["school_homeroom"].search(
            self._get_homeroom_criteria() + [("id", "not in", linked.ids)],
            order="id",
        )
        existing = {}
        for line in self.assignment_ids.filtered(self._is_homeroom_line):
            existing.setdefault(self._get_homeroom_line_key(line), line)
        groups = OrderedDict()
        for homeroom in homerooms:
            key = self._get_homeroom_group_key(homeroom)
            groups[key] = groups.get(key, homeroom.browse()) | homeroom
        assignment_model = self.env["manpower_planning_assignment"]
        for key, group in groups.items():
            line = existing.get(key)
            if line:
                line.write({"homeroom_ids": [(4, x.id) for x in group]})
                continue
            assignment_model.create(self._prepare_homeroom_assignment_data(group))

    def _check_import_homeroom_condition(self):
        """Tell whether the planning can import the homeroom teachers.

        :return: True when the planning is in draft, has a school and an
            academic year, and the school has a homeroom teacher
            assignment type; never raises
        """
        self.ensure_one()
        return bool(
            self.state == "draft"
            and self.school_id
            and self.academic_year_id
            and self.school_id.manpower_homeroom_type_id
        )

    def _get_homeroom_criteria(self):
        """Build the domain of the homerooms to import.

        Extension point: override to narrow or widen the source.

        :return: search domain of the open homerooms of the school and
            of the academic year of the planning
        """
        self.ensure_one()
        return [
            ("state", "=", "open"),
            ("school_id", "=", self.school_id.id),
            ("academic_year_id", "=", self.academic_year_id.id),
        ]

    def _get_homeroom_group_key(self, homeroom):
        """Build the key that decides which homerooms share a line.

        Extension point: override to group the homerooms differently.

        :param homeroom: a ``school_homeroom`` record
        :return: tuple of the class id and the teacher employee id; the
            employee id is False when there is no teacher employee
        """
        return (
            homeroom.grade_class_id.id,
            homeroom.teacher_id.employee_id.id,
        )

    def _is_homeroom_line(self, line):
        """Tell whether an assignment line is an imported homeroom line.

        :param line: a ``manpower_planning_assignment`` record
        :return: True when the line was imported and has homerooms
        """
        return bool(line.is_imported and line.homeroom_ids)

    def _get_homeroom_line_key(self, line):
        """Build the group key of an existing imported homeroom line.

        It is the same key as ``_get_homeroom_group_key``, built from
        the first homeroom and the employee of the line.

        :param line: an imported ``manpower_planning_assignment`` record
        :return: tuple of the class id and the employee id of the line
        """
        return (
            line.homeroom_ids[0].grade_class_id.id,
            line.employee_id.id,
        )

    def _prepare_homeroom_assignment_data(self, homerooms):
        """Build the values of the assignment line of a homeroom group.

        Extension point: override to carry extra fields into the line.

        :param homerooms: the ``school_homeroom`` records of one group
        :return: dict of ``manpower_planning_assignment`` values; the
            hours are the default hours of the homeroom teacher type
        """
        self.ensure_one()
        assignment_type = self.school_id.manpower_homeroom_type_id
        return {
            "planning_id": self.id,
            "type_id": assignment_type.id,
            "employee_id": homerooms[0].teacher_id.employee_id.id,
            "hours": assignment_type.default_hours,
            "class_count": 1,
            "is_imported": True,
            "homeroom_ids": [(6, 0, homerooms.ids)],
        }
