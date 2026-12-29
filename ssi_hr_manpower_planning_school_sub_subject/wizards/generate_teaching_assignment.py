# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class GenerateTeachingAssignment(models.TransientModel):
    # Make the teaching assignment lines per sub subject. The context key
    # ``manpower_sub_subject_id`` carries the sub subject of the plan line
    # being generated.

    _inherit = "generate_teaching_assignment"

    def _prepare_assignment_line_data(
        self, assignment, homeroom, plan_line, role, study_group=None
    ):
        """Carry the sub subject of the plan line into the assignment line.

        :param assignment: the ``school_teaching_assignment`` record
        :param homeroom: the ``school_homeroom`` record taught
        :param plan_line: the ``manpower_planning_teaching`` record
        :param role: ``main`` or ``assistant``
        :param study_group: the ``school_study_group`` record taught
        :return: dict of ``school_teaching_assignment_line`` values
        :rtype: dict
        """
        result = super()._prepare_assignment_line_data(
            assignment, homeroom, plan_line, role, study_group=study_group
        )
        if plan_line.sub_subject_id:
            result["sub_subject_id"] = plan_line.sub_subject_id.id
        return result

    def _generate_plan_line(self, plan_line, report):
        """Run the generation of a sub subject line under its sub subject.

        :param plan_line: a ``manpower_planning_teaching`` record with a
            teacher
        :param report: the report dict that collects the result
        :return: nothing
        """
        record = self
        if plan_line.sub_subject_id:
            record = self.with_context(
                manpower_sub_subject_id=plan_line.sub_subject_id.id
            )
        super(GenerateTeachingAssignment, record)._generate_plan_line(plan_line, report)

    def _has_main_teacher(self, study_group):
        """Tell whether a group has a main teacher of the sub subject.

        :param study_group: a ``school_study_group`` record
        :return: under a sub subject, True when an active main line of the
            group has that sub subject or none; otherwise the result of
            the parent
        :rtype: bool
        """
        sub_subject_id = self.env.context.get("manpower_sub_subject_id")
        if not sub_subject_id:
            return super()._has_main_teacher(study_group)
        self.ensure_one()
        return bool(
            self.env["school_teaching_assignment_line"]
            .sudo()
            .search_count(
                [
                    ("study_group_id", "=", study_group.id),
                    ("role", "=", "main"),
                    ("ended", "=", False),
                    ("assignment_id.state", "!=", "terminate"),
                    ("sub_subject_id", "in", [sub_subject_id, False]),
                ]
            )
        )

    def _is_taken(self, teacher, homeroom, subject, role, study_group=None):
        """Tell whether a sub subject line cannot be made.

        :param teacher: the ``school_teacher`` record
        :param homeroom: the ``school_homeroom`` record
        :param subject: the ``school_subject`` record
        :param role: ``main`` or ``assistant``
        :param study_group: the ``school_study_group`` record, which
            replaces the homeroom
        :return: under a sub subject, only the lines of that sub subject or
            of the whole subject count; otherwise the result of the parent
        :rtype: bool
        """
        sub_subject_id = self.env.context.get("manpower_sub_subject_id")
        if not sub_subject_id:
            return super()._is_taken(
                teacher, homeroom, subject, role, study_group=study_group
            )
        self.ensure_one()
        line_model = self.env["school_teaching_assignment_line"].sudo()
        if study_group:
            target = ("study_group_id", "=", study_group.id)
        else:
            target = ("homeroom_id", "=", homeroom.id)
        base = [
            target,
            ("subject_id", "=", subject.id),
            ("sub_subject_id", "in", [sub_subject_id, False]),
            ("assignment_id.state", "!=", "terminate"),
            ("ended", "=", False),
        ]
        if role == "main" and line_model.search_count(base + [("role", "=", "main")]):
            return True
        return bool(line_model.search_count(base + [("teacher_id", "=", teacher.id)]))

    def _report_groups_without_plan(self, report):
        """Report the groups beyond the plan, per sub subject.

        Override of the parent without ``super()``: the planned number of
        groups is summed per subject, sub subject and grade, and a group is
        free when it has no main teacher of that sub subject. Without sub
        subjects the result is the same as the parent.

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
