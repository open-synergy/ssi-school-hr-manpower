# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import html_escape


class GenerateTeachingAssignment(models.TransientModel):
    """
    Wizard that makes the school teaching assignments of one academic
    term from the teaching lines of a done school manpower planning.
    Each teacher of a line gets one draft teaching assignment in the
    term, with one main line per class of the plan line, and the
    co-teacher gets assistant lines in the same way. A Subject Class
    Group line gets one main line per group of the subject and grade that
    has no main teacher yet, up to its number of groups. A teacher that has
    an assignment in the term that is not a draft is skipped, and so is
    a homeroom and subject that already has a main teacher. The lines
    made are linked to the plan line, so running the wizard again adds
    nothing. The result is shown on the wizard and posted on the
    planning.
    """

    _name = "generate_teaching_assignment"
    _description = "Generate Teaching Assignment from Manpower Planning"

    planning_id = fields.Many2one(
        string="# Manpower Planning",
        comodel_name="manpower_planning",
        required=True,
        ondelete="cascade",
        help="Done manpower planning whose teaching lines are turned into "
        "teaching assignments.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        related="planning_id.academic_year_id",
        help="Academic year of the planning. Only the academic terms of "
        "that year can be selected.",
    )
    allowed_academic_term_ids = fields.Many2many(
        string="Allowed Academic Terms",
        comodel_name="school_academic_term",
        compute="_compute_allowed_academic_term_ids",
        help="Academic terms that can be selected, following the academic "
        "year of the planning.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        required=True,
        ondelete="restrict",
        help="Academic term (semester) the teaching assignments are made " "for.",
    )
    result_summary = fields.Html(
        string="Result",
        readonly=True,
        help="Report of what was made, added and skipped. It is also "
        "posted on the manpower planning.",
    )

    @api.depends("academic_year_id")
    def _compute_allowed_academic_term_ids(self):
        """Limit the selectable terms to the year of the planning."""
        term_model = self.env["school_academic_term"]
        for record in self:
            result = term_model.search([("year_id", "=", record.academic_year_id.id)])
            record.allowed_academic_term_ids = result

    @api.model
    def default_get(self, fields_list):
        """Prefill the planning the wizard was opened from.

        The planning comes from the default of the opening button or,
        failing that, from the active record of the context.

        :param fields_list: field names requested by the client
        :return: dict of default values
        """
        res = super().default_get(fields_list)
        context = self.env.context
        if (
            "planning_id" in fields_list
            and not res.get("planning_id")
            and context.get("active_model") == "manpower_planning"
        ):
            res["planning_id"] = context.get("active_id")
        return res

    def action_confirm(self):
        """Generate the teaching assignments and show the result.

        :return: an ``ir.actions.act_window`` dict that reopens this
            wizard with the result report
        """
        for record in self.sudo():
            result = record._generate_teaching_assignment()
        return result

    def _check_planning_condition(self):
        """Tell whether the planning can generate teaching assignments.

        :return: True when the planning is done and has a school and an
            academic year, and the term belongs to that year; never
            raises
        """
        self.ensure_one()
        planning = self.planning_id
        return bool(
            planning.state == "done"
            and planning.school_id
            and planning.academic_year_id
            and self.academic_term_id.year_id == planning.academic_year_id
        )

    def _get_homeroom_criteria(self, grade_class):
        """Build the domain of the homeroom of a class in the term.

        Extension point: override to narrow or widen the homeroom.

        :param grade_class: a ``school_grade_class`` record
        :return: search domain of the homerooms of the class in the
            selected term and the school of the planning, not cancelled
        """
        self.ensure_one()
        return [
            ("grade_class_id", "=", grade_class.id),
            ("academic_term_id", "=", self.academic_term_id.id),
            ("school_id", "=", self.planning_id.school_id.id),
            ("state", "!=", "cancel"),
        ]

    def _get_assignment_criteria(self, teacher):
        """Build the domain of the assignment of a teacher in the term.

        Extension point: override to change which assignment is found.

        :param teacher: a ``school_teacher`` record
        :return: search domain of the assignments of the teacher in the
            selected term that are not terminated
        """
        self.ensure_one()
        return [
            ("teacher_id", "=", teacher.id),
            ("academic_term_id", "=", self.academic_term_id.id),
            ("state", "!=", "terminate"),
        ]

    def _prepare_assignment_data(self, teacher):
        """Build the values of a new draft teaching assignment.

        Extension point: override to carry extra fields.

        :param teacher: a ``school_teacher`` record
        :return: dict of ``school_teaching_assignment`` values
        """
        self.ensure_one()
        return {
            "teacher_id": teacher.id,
            "academic_term_id": self.academic_term_id.id,
        }

    def _get_study_group_criteria(self, plan_line):
        """Build the domain of the subject class groups of a plan line.

        Extension point: override to narrow or widen the groups.

        :param plan_line: a ``manpower_planning_teaching`` record
        :return: search domain of the groups of the subject and grade in
            the selected term and the school of the planning, not
            cancelled
        """
        self.ensure_one()
        return [
            ("subject_id", "=", plan_line.subject_id.id),
            ("grade_id", "=", plan_line.grade_id.id),
            ("academic_term_id", "=", self.academic_term_id.id),
            ("school_id", "=", self.planning_id.school_id.id),
            ("state", "!=", "cancel"),
        ]

    def _has_main_teacher(self, study_group):
        """Tell whether a subject class group has an active main teacher.

        The context key ``manpower_sub_subject_id`` narrows the check to
        one sub subject.

        :param study_group: a ``school_study_group`` record
        :return: True when a line that is not ended, of an assignment
            that is not terminated, is the main line of the group; under a
            sub subject only the lines of that sub subject or of none
            count
        :rtype: bool
        """
        self.ensure_one()
        sub_subject_id = self.env.context.get("manpower_sub_subject_id")
        criteria = [
            ("study_group_id", "=", study_group.id),
            ("role", "=", "main"),
            ("ended", "=", False),
            ("assignment_id.state", "!=", "terminate"),
        ]
        if sub_subject_id:
            criteria.append(("sub_subject_id", "in", [sub_subject_id, False]))
        return bool(
            self.env["school_teaching_assignment_line"].sudo().search_count(criteria)
        )

    def _prepare_assignment_line_data(
        self, assignment, homeroom, plan_line, role, study_group=None
    ):
        """Build the values of one teaching assignment line.

        Extension point: override to carry extra fields.

        :param assignment: the ``school_teaching_assignment`` record
        :param homeroom: the ``school_homeroom`` record taught
        :param plan_line: the ``manpower_planning_teaching`` record
        :param role: ``main`` or ``assistant``
        :param study_group: the ``school_study_group`` record taught; it
            replaces the homeroom
        :return: dict of ``school_teaching_assignment_line`` values
        """
        self.ensure_one()
        result = {
            "assignment_id": assignment.id,
            "subject_id": plan_line.subject_id.id,
            "role": role,
            "weekly_hours": plan_line.weekly_hours,
        }
        if study_group:
            result["study_group_id"] = study_group.id
        else:
            result["homeroom_id"] = homeroom.id
        if plan_line.sub_subject_id:
            result["sub_subject_id"] = plan_line.sub_subject_id.id
        return result

    def _generate_teaching_assignment(self):
        """Make the teaching assignments of the planning for the term.

        Side effects: creates ``school_teacher`` records for employees
        that have none, creates draft ``school_teaching_assignment``
        records, adds lines to draft assignments, links the lines made
        to the plan lines, writes the result report on the wizard and
        posts it on the planning.

        :raises UserError: when the planning is not done, has no school
            or academic year, or the term is not a term of that year
        :return: an ``ir.actions.act_window`` dict that reopens this
            wizard with the result report
        """
        self.ensure_one()
        if not self._check_planning_condition():
            error_message = _(
                """
Context: Generate teaching assignment
Database ID: %s
Problem: Manpower planning is not done, has no school or academic year, or
the academic term is not a term of its academic year
Solution: Select a done manpower planning with a school and an academic
year, and an academic term of that year
"""
            )
            raise UserError(error_message % (self.planning_id.id,))
        report = {}
        for plan_line in self.planning_id.teaching_ids:
            if not plan_line.employee_id:
                self._add_report(
                    report,
                    "vacant",
                    "%s / %s" % (plan_line.subject_id.name, plan_line.grade_id.name),
                )
                continue
            self._generate_plan_line(plan_line, report)
        self._report_groups_without_plan(report)
        body = self._render_report(report)
        self.write({"result_summary": body})
        self.planning_id.message_post(body=body)
        return {
            "type": "ir.actions.act_window",
            "name": _("Generate Teaching Assignment"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

    def _generate_plan_line(self, plan_line, report):
        """Make the assignment lines of one teaching line of the plan.

        A line with a sub subject runs under the context key
        ``manpower_sub_subject_id``.

        :param plan_line: a ``manpower_planning_teaching`` record with a
            teacher
        :param report: the report dict that collects the result
        :return: nothing
        """
        self.ensure_one()
        record = self
        if plan_line.sub_subject_id:
            record = self.with_context(
                manpower_sub_subject_id=plan_line.sub_subject_id.id
            )
        if plan_line.load_basis == "group":
            record._generate_group_plan_line(plan_line, report)
            return
        for grade_class in plan_line.grade_class_ids:
            homeroom = record.env["school_homeroom"].search(
                record._get_homeroom_criteria(grade_class), limit=1
            )
            if not homeroom:
                record._add_report(report, "no_homeroom", grade_class.name)
                continue
            record._generate_assignment_line(
                plan_line, homeroom, plan_line.employee_id, "main", report
            )
            if plan_line.co_employee_id:
                record._generate_assignment_line(
                    plan_line, homeroom, plan_line.co_employee_id, "assistant", report
                )

    def _generate_group_plan_line(self, plan_line, report):
        """Make the assignment lines of a Subject Class Group plan line.

        The groups already linked to the plan line count toward its
        number of groups. The groups without a main teacher are then taken
        by name until the number is reached; the missing ones are
        reported as not formed yet.

        :param plan_line: a ``manpower_planning_teaching`` record with a
            teacher and load basis ``group``
        :param report: the report dict that collects the result
        :return: nothing
        """
        self.ensure_one()
        groups = self.env["school_study_group"].search(
            self._get_study_group_criteria(plan_line)
        )
        linked = plan_line.teaching_assignment_line_ids.filtered(
            lambda x: x.role == "main" and x.study_group_id in groups
        ).mapped("study_group_id")
        free = (groups - linked).filtered(lambda x: not self._has_main_teacher(x))
        needed = max(plan_line.group_count - len(linked), 0)
        selected = free.sorted(lambda x: (x.name or "", x.id))[:needed]
        if len(selected) < needed:
            self._add_report(
                report,
                "not_formed",
                "%s / %s: %s"
                % (
                    plan_line.subject_id.name,
                    plan_line.grade_id.name,
                    needed - len(selected),
                ),
            )
        no_homeroom = self.env["school_homeroom"]
        for study_group in linked | selected:
            self._generate_assignment_line(
                plan_line,
                no_homeroom,
                plan_line.employee_id,
                "main",
                report,
                study_group=study_group,
            )
            if plan_line.co_employee_id:
                self._generate_assignment_line(
                    plan_line,
                    no_homeroom,
                    plan_line.co_employee_id,
                    "assistant",
                    report,
                    study_group=study_group,
                )

    def _report_groups_without_plan(self, report):
        """Report the groups of the term that the planning does not plan.

        The planned number of groups is the sum of the number of groups of
        the Subject Class Group lines per subject, sub subject and grade.
        The groups beyond it are reported by the name of the groups that
        still have no main teacher of that sub subject.

        :param report: the report dict that collects the result
        :return: nothing
        """
        self.ensure_one()
        planned = {}
        for line in self.planning_id.teaching_ids.filtered(
            lambda x: x.load_basis == "group"
        ):
            key = (line.subject_id.id, line.sub_subject_id.id, line.grade_id.id)
            planned[key] = planned.get(key, 0) + line.group_count
        groups = self.env["school_study_group"].search(
            [
                ("academic_term_id", "=", self.academic_term_id.id),
                ("school_id", "=", self.planning_id.school_id.id),
                ("state", "!=", "cancel"),
            ]
        )
        keys = {(x.subject_id.id, x.grade_id.id) for x in groups}
        for subject_id, grade_id in sorted(keys):
            matching = groups.filtered(
                lambda x: x.subject_id.id == subject_id and x.grade_id.id == grade_id
            )
            sub_subject_ids = sorted(
                {k[1] for k in planned if k[0] == subject_id and k[2] == grade_id},
                key=int,
            ) or [False]
            for sub_subject_id in sub_subject_ids:
                key = (subject_id, sub_subject_id, grade_id)
                surplus = len(matching) - planned.get(key, 0)
                if surplus > 0:
                    self._report_surplus_groups(
                        report, matching, sub_subject_id, surplus
                    )

    def _report_surplus_groups(self, report, matching, sub_subject_id, surplus):
        """Report the surplus groups of one sub subject.

        :param report: the report dict that collects the result
        :param matching: the groups of one subject and grade
        :param sub_subject_id: id of the sub subject, False for none
        :param int surplus: number of groups beyond the plan
        :return: nothing
        """
        self.ensure_one()
        record = self.with_context(manpower_sub_subject_id=sub_subject_id)
        free = matching.filtered(lambda x: not record._has_main_teacher(x))
        sub_subject = self.env["school_sub_subject"].browse(sub_subject_id or [])
        for study_group in free.sorted(lambda x: (x.name or "", x.id))[-surplus:]:
            text = study_group.display_name
            if sub_subject:
                text = "%s / %s" % (text, sub_subject.name)
            self._add_report(report, "without_plan", text)

    def _generate_assignment_line(
        self, plan_line, homeroom, employee, role, report, study_group=None
    ):
        """Make one assignment line for a teacher, a homeroom and a role.

        The line is skipped, with a report entry, when the teacher has
        an assignment in the term that is not a draft, or when the
        homeroom and subject are already taken. A line that the plan
        line already links is skipped without any report entry.

        :param plan_line: the ``manpower_planning_teaching`` record
        :param homeroom: the ``school_homeroom`` record taught, empty for
            a subject class group
        :param employee: the ``hr.employee`` record that teaches
        :param role: ``main`` or ``assistant``
        :param report: the report dict that collects the result
        :param study_group: the ``school_study_group`` record taught
        :return: nothing
        """
        self.ensure_one()
        study_group = study_group or self.env["school_study_group"]
        done = plan_line.teaching_assignment_line_ids.filtered(
            lambda x: x.homeroom_id == homeroom
            and x.study_group_id == study_group
            and x.role == role
        )
        if done:
            return
        teacher = self._get_or_create_teacher(employee, report)
        assignment = self.env["school_teaching_assignment"].search(
            self._get_assignment_criteria(teacher), limit=1
        )
        if assignment and assignment.state != "draft":
            state_label = dict(assignment._fields["state"].selection)[assignment.state]
            self._add_report(
                report, "skipped_teacher", "%s (%s)" % (teacher.name, state_label)
            )
            return
        if self._is_taken(
            teacher, homeroom, plan_line.subject_id, role, study_group=study_group
        ):
            self._add_report(
                report,
                "taken",
                "%s / %s"
                % (
                    (study_group or homeroom).display_name,
                    plan_line.subject_id.name,
                ),
            )
            return
        new_ids = report.setdefault("new_assignment_ids", [])
        if not assignment:
            assignment = self.env["school_teaching_assignment"].create(
                self._prepare_assignment_data(teacher)
            )
            new_ids.append(assignment.id)
            self._add_report(report, "created", teacher.name)
        elif assignment.id not in new_ids:
            self._add_report(report, "added", teacher.name)
        line = self.env["school_teaching_assignment_line"].create(
            self._prepare_assignment_line_data(
                assignment, homeroom, plan_line, role, study_group=study_group
            )
        )
        values = {"teaching_assignment_line_ids": [(4, line.id)]}
        if study_group:
            values["study_group_ids"] = [(4, study_group.id)]
        plan_line.write(values)

    def _get_or_create_teacher(self, employee, report):
        """Find the school teacher of an employee, or make one.

        :param employee: an ``hr.employee`` record
        :param report: the report dict that collects the result
        :return: the ``school_teacher`` record of the employee
        """
        self.ensure_one()
        planning = self.planning_id
        teacher = planning._get_teacher(employee)
        if not teacher:
            teacher = (
                self.env["school_teacher"]
                .sudo()
                .create(planning._prepare_teacher_data(employee))
            )
            self._add_report(report, "new_teacher", teacher.name)
        return teacher

    def _is_taken(self, teacher, homeroom, subject, role, study_group=None):
        """Tell whether a homeroom or group and subject cannot take a line.

        A main line is refused when the homeroom and subject already
        have a main teacher in the term, and any line is refused when
        the teacher already teaches that subject in the homeroom, as
        the teaching assignment would refuse them. Lines of terminated
        assignments and ended lines do not count. Under the context key
        ``manpower_sub_subject_id`` only the lines of that sub subject or
        of the whole subject count.

        :param teacher: the ``school_teacher`` record
        :param homeroom: the ``school_homeroom`` record
        :param subject: the ``school_subject`` record
        :param role: ``main`` or ``assistant``
        :param study_group: the ``school_study_group`` record, which
            replaces the homeroom
        :return: True when the line cannot be made
        """
        self.ensure_one()
        line_model = self.env["school_teaching_assignment_line"].sudo()
        if study_group:
            target = ("study_group_id", "=", study_group.id)
        else:
            target = ("homeroom_id", "=", homeroom.id)
        base = [
            target,
            ("subject_id", "=", subject.id),
            ("assignment_id.state", "!=", "terminate"),
            ("ended", "=", False),
        ]
        sub_subject_id = self.env.context.get("manpower_sub_subject_id")
        if sub_subject_id:
            base.append(("sub_subject_id", "in", [sub_subject_id, False]))
        if role == "main" and line_model.search_count(base + [("role", "=", "main")]):
            return True
        return bool(line_model.search_count(base + [("teacher_id", "=", teacher.id)]))

    @api.model
    def _add_report(self, report, key, text):
        """Add one entry to a section of the report, once.

        :param report: the report dict that collects the result
        :param key: name of the section
        :param text: text of the entry
        :return: nothing
        """
        entries = report.setdefault(key, [])
        if text not in entries:
            entries.append(text)

    def _render_report(self, report):
        """Render the report as html.

        :param report: the report dict that collects the result
        :return: html text listing the sections that have entries, or a
            line telling that nothing was made
        """
        self.ensure_one()
        sections = [
            ("created", _("Teaching assignments created")),
            ("added", _("Lines added to a draft teaching assignment of")),
            ("skipped_teacher", _("Teachers skipped, assignment not in draft")),
            ("no_homeroom", _("Classes skipped, no homeroom in the term")),
            ("taken", _("Homerooms and subjects skipped, already taken")),
            ("not_formed", _("Groups not formed yet")),
            ("without_plan", _("Groups without plan")),
            ("new_teacher", _("Teachers made from employees")),
            ("vacant", _("Vacant lines skipped")),
        ]
        parts = []
        for key, title in sections:
            entries = report.get(key)
            if not entries:
                continue
            items = "".join("<li>%s</li>" % html_escape(x) for x in entries)
            parts.append("<p><b>%s</b></p><ul>%s</ul>" % (html_escape(title), items))
        if not parts:
            parts.append("<p>%s</p>" % html_escape(_("Nothing was generated.")))
        return "".join(parts)
