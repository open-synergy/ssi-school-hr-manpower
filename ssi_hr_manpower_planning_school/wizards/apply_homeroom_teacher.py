# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, api, fields, models
from odoo.exceptions import UserError
from odoo.tools import html_escape


class ApplyHomeroomTeacher(models.TransientModel):
    """
    Wizard that writes the homeroom teachers of a done school manpower
    planning to the school homerooms of one academic term. Each
    homeroom teacher line of the term is applied to the homeroom of its
    class: a missing homeroom is made as a draft, the teacher of a draft
    homeroom is filled or overwritten, and a homeroom that is already
    confirmed, open or done is left as it is and only reported. Vacant
    lines and classes with more than one homeroom are skipped. The
    homeroom is linked to the plan line, so running the wizard again
    adds nothing. The result is shown on the wizard and posted on the
    planning.
    """

    _name = "apply_homeroom_teacher"
    _description = "Apply Homeroom Teacher from Manpower Planning"

    planning_id = fields.Many2one(
        string="# Manpower Planning",
        comodel_name="manpower_planning",
        required=True,
        ondelete="cascade",
        help="Done manpower planning whose homeroom teacher lines are "
        "written to the school homerooms.",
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
        help="Academic term (semester) the homeroom teachers are applied " "for.",
    )
    result_summary = fields.Html(
        string="Result",
        readonly=True,
        help="Report of what was filled, made, overwritten and skipped. "
        "It is also posted on the manpower planning.",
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
        """Apply the homeroom teachers and show the result.

        :return: an ``ir.actions.act_window`` dict that reopens this
            wizard with the result report
        """
        for record in self.sudo():
            result = record._apply_homeroom_teacher()
        return result

    def _check_planning_condition(self):
        """Tell whether the planning can apply homeroom teachers.

        :return: True when the planning is done and has a school and an
            academic year; never raises
        """
        self.ensure_one()
        planning = self.planning_id
        return bool(
            planning.state == "done"
            and planning.school_id
            and planning.academic_year_id
        )

    def _check_academic_term_condition(self):
        """Tell whether the term belongs to the planning academic year.

        :return: True when valid; never raises
        """
        self.ensure_one()
        return self.academic_term_id.year_id == self.planning_id.academic_year_id

    def _get_homeroom_criteria(self, plan_line):
        """Build the domain of the homeroom of a plan line.

        Extension point: override to narrow or widen the homeroom.

        :param plan_line: a ``manpower_planning_homeroom`` record
        :return: search domain of the homerooms of the class in the
            selected term, the school and the academic year of the
            planning, not cancelled
        """
        self.ensure_one()
        planning = self.planning_id
        return [
            ("school_id", "=", planning.school_id.id),
            ("academic_year_id", "=", planning.academic_year_id.id),
            ("academic_term_id", "=", self.academic_term_id.id),
            ("grade_class_id", "=", plan_line.grade_class_id.id),
            ("state", "!=", "cancel"),
        ]

    def _get_teacher(self, employee):
        """Find the school teacher of an employee.

        Extension point: override to change how the teacher is found;
        it follows the planning by default.

        :param employee: an ``hr.employee`` record
        :return: the ``school_teacher`` record of the employee, empty
            when the employee has no teacher record
        """
        self.ensure_one()
        return self.planning_id._get_teacher(employee)

    def _prepare_teacher_data(self, employee):
        """Build the values of a school teacher made from an employee.

        Extension point: override to carry extra fields; it follows the
        planning by default.

        :param employee: an ``hr.employee`` record
        :return: dict of ``school_teacher`` values
        """
        self.ensure_one()
        return self.planning_id._prepare_teacher_data(employee)

    def _prepare_homeroom_data(self, plan_line, teacher):
        """Build the values of a new draft school homeroom.

        Extension point: override to carry extra fields. The capacity is
        written here because the homeroom only fills it by onchange.

        :param plan_line: the ``manpower_planning_homeroom`` record
        :param teacher: the ``school_teacher`` record of the plan line
        :return: dict of ``school_homeroom`` values
        """
        self.ensure_one()
        planning = self.planning_id
        return {
            "date": fields.Date.context_today(self),
            "academic_year_id": planning.academic_year_id.id,
            "academic_term_id": self.academic_term_id.id,
            "school_id": planning.school_id.id,
            "grade_id": plan_line.grade_class_id.grade_id.id,
            "grade_class_id": plan_line.grade_class_id.id,
            "capacity": plan_line.grade_class_id.capacity,
            "teacher_id": teacher.id,
        }

    def _apply_homeroom_teacher(self):
        """Apply the homeroom teacher lines of the planning to the term.

        Side effects: creates ``school_teacher`` records for employees
        that have none, creates draft ``school_homeroom`` records for
        classes without a homeroom, writes the teacher of draft
        homerooms, links the homerooms to the plan lines, posts a
        message on each homeroom that was filled, made or overwritten,
        writes the result report on the wizard and posts it on the
        planning.

        :raises UserError: when the planning is not done, has no school
            or academic year, or the term is not a term of that year
        :return: an ``ir.actions.act_window`` dict that reopens this
            wizard with the result report
        """
        self.ensure_one()
        planning = self.planning_id
        if not self._check_planning_condition():
            error_message = _(
                """
Context: Apply homeroom teacher
Database ID: %s
Problem: Manpower planning is not done, or it has no school or academic year
Solution: Select a done manpower planning with a school and an academic year
"""
            )
            raise UserError(error_message % (planning.id,))
        if not self._check_academic_term_condition():
            error_message = _(
                """
Context: Apply homeroom teacher
Database ID: %s
Problem: The academic term is not a term of the academic year of the
manpower planning
Solution: Select an academic term of the academic year of the planning
"""
            )
            raise UserError(error_message % (planning.id,))
        report = {}
        plan_lines = planning.homeroom_teacher_ids.filtered(
            lambda x: x.academic_term_id == self.academic_term_id
        )
        for plan_line in plan_lines:
            self._apply_plan_line(plan_line, report)
        body = self._render_report(report)
        self.write({"result_summary": body})
        planning.message_post(body=body)
        return {
            "type": "ir.actions.act_window",
            "name": _("Apply Homeroom Teacher"),
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }

    def _apply_plan_line(self, plan_line, report):
        """Apply one homeroom teacher line to the homeroom of its class.

        :param plan_line: a ``manpower_planning_homeroom`` record
        :param report: the report dict that collects the result
        :return: nothing
        """
        self.ensure_one()
        class_name = plan_line.grade_class_id.name
        if not plan_line.employee_id:
            self._add_report(report, "vacant", class_name)
            return
        homerooms = self.env["school_homeroom"].search(
            self._get_homeroom_criteria(plan_line)
        )
        if len(homerooms) > 1:
            self._add_report(report, "multiple", class_name)
            return
        teacher = self._get_or_create_teacher(plan_line.employee_id, report)
        if not homerooms:
            homeroom = self.env["school_homeroom"].create(
                self._prepare_homeroom_data(plan_line, teacher)
            )
            self._post_homeroom_message(homeroom)
            self._add_report(report, "created", class_name)
        else:
            homeroom = homerooms
            self._apply_existing_homeroom(plan_line, homeroom, teacher, report)
        plan_line.write({"homeroom_id": homeroom.id})

    def _apply_existing_homeroom(self, plan_line, homeroom, teacher, report):
        """Write the planned teacher to a homeroom that already exists.

        A draft homeroom gets the teacher filled or overwritten, and a
        homeroom that is not a draft is left as it is and reported.

        :param plan_line: the ``manpower_planning_homeroom`` record
        :param homeroom: the single ``school_homeroom`` record found
        :param teacher: the ``school_teacher`` record of the plan line
        :param report: the report dict that collects the result
        :return: nothing
        """
        self.ensure_one()
        class_name = plan_line.grade_class_id.name
        old_teacher = homeroom.teacher_id
        if homeroom.state != "draft":
            state_label = dict(homeroom._fields["state"].selection)[homeroom.state]
            text = "%s (%s)" % (class_name, state_label)
            if old_teacher and old_teacher != teacher:
                text = "%s: %s -> %s" % (text, old_teacher.name, teacher.name)
            self._add_report(report, "not_changed", text)
        elif old_teacher == teacher:
            self._add_report(report, "same", class_name)
        elif not old_teacher:
            homeroom.write({"teacher_id": teacher.id})
            self._post_homeroom_message(homeroom)
            self._add_report(report, "filled", class_name)
        else:
            homeroom.write({"teacher_id": teacher.id})
            self._post_homeroom_message(homeroom)
            self._add_report(
                report,
                "overwritten",
                "%s: %s -> %s" % (class_name, old_teacher.name, teacher.name),
            )

    def _post_homeroom_message(self, homeroom):
        """Post on the homeroom that the planning filled its teacher.

        :param homeroom: the ``school_homeroom`` record written
        :return: nothing
        """
        self.ensure_one()
        homeroom.message_post(
            body=_("Homeroom teacher filled from %s") % self.planning_id.name
        )

    def _get_or_create_teacher(self, employee, report):
        """Find the school teacher of an employee, or make one.

        :param employee: an ``hr.employee`` record
        :param report: the report dict that collects the result
        :return: the ``school_teacher`` record of the employee
        """
        self.ensure_one()
        teacher = self._get_teacher(employee)
        if not teacher:
            teacher = (
                self.env["school_teacher"]
                .sudo()
                .create(self._prepare_teacher_data(employee))
            )
            self._add_report(report, "new_teacher", teacher.name)
        return teacher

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
            line telling that nothing was applied
        """
        self.ensure_one()
        sections = [
            ("filled", _("Homeroom teachers filled")),
            ("created", _("Draft homerooms created")),
            ("overwritten", _("Draft homeroom teachers overwritten")),
            ("same", _("Draft homerooms that already have the teacher")),
            ("not_changed", _("Homerooms not changed, already confirmed or later")),
            ("multiple", _("Classes skipped, more than one homeroom in the term")),
            ("vacant", _("Vacant lines skipped")),
            ("new_teacher", _("Teachers made from employees")),
        ]
        parts = []
        for key, title in sections:
            entries = report.get(key)
            if not entries:
                continue
            items = "".join("<li>%s</li>" % html_escape(x) for x in entries)
            parts.append("<p><b>%s</b></p><ul>%s</ul>" % (html_escape(title), items))
        if not parts:
            parts.append("<p>%s</p>" % html_escape(_("Nothing was applied.")))
        return "".join(parts)
