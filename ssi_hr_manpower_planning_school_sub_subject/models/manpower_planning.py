# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, models


class ManpowerPlanning(models.Model):
    # Generate one teaching line per sub subject for the curriculum lines
    # that have sub subjects.

    _name = "manpower_planning"
    _inherit = "manpower_planning"

    def _check_generate_teaching_line_condition(self, line):
        """Skip the curriculum lines that have sub subjects.

        Those lines are generated per sub subject by
        ``_generate_sub_subject_teaching``.

        :param line: a ``school_curriculum_line`` record
        :return: False when the line has sub subjects, otherwise the
            result of the parent
        :rtype: bool
        """
        self.ensure_one()
        if line.sub_subject_ids:
            return False
        return super()._check_generate_teaching_line_condition(line)

    def _generate_teaching_from_curriculum(self):
        """Also create the teaching lines of the sub subjects.

        :raises UserError: when the planning is not a draft or has no
            curriculum
        :return: nothing
        """
        super()._generate_teaching_from_curriculum()
        self._generate_sub_subject_teaching()

    def _check_generate_sub_subject_condition(self, line):
        """Tell whether a curriculum line gets sub subject teaching lines.

        :param line: a ``school_curriculum_line`` record
        :return: True when the line has sub subjects and passes the
            condition of the parent
        :rtype: bool
        """
        self.ensure_one()
        if not line.sub_subject_ids:
            return False
        return super()._check_generate_teaching_line_condition(line)

    def _generate_sub_subject_teaching(self):
        """Create one teaching line per sub subject of the curriculums.

        A sub subject that gets 0 weekly hours has no line. A subject, sub
        subject and grade that already has a teaching line is skipped, so
        is a curriculum line and sub subject already generated, and a
        Class Group line of a grade without a class in the school.

        :return: nothing
        """
        self.ensure_one()
        class_model = self.env["school_grade_class"]
        teaching_model = self.env["manpower_planning_teaching"]
        done = {
            (x.subject_id.id, x.sub_subject_id.id, x.grade_id.id)
            for x in self.teaching_ids
        }
        done_lines = {
            (x.curriculum_line_id.id, x.sub_subject_id.id) for x in self.teaching_ids
        }
        for line in self.curriculum_ids.mapped("line_ids"):
            if not self._check_generate_sub_subject_condition(line):
                continue
            grade_classes = class_model.search(
                self._get_curriculum_class_criteria(line)
            )
            if not grade_classes and self._get_curriculum_load_basis(line) == "class":
                continue
            for row, hours in line._split_manpower_weekly_hours().items():
                sub_id = row.sub_subject_id.id
                key = (line.subject_id.id, sub_id, line.grade_id.id)
                if not hours or key in done or (line.id, sub_id) in done_lines:
                    continue
                teaching_model.create(
                    self._prepare_sub_subject_teaching_data(
                        line, grade_classes, row, hours
                    )
                )
                done.add(key)

    def _prepare_sub_subject_teaching_data(self, line, grade_classes, row, hours):
        """Build the values of the teaching line of one sub subject.

        Extension point: override to carry extra fields into the line.

        :param line: the source ``school_curriculum_line`` record
        :param grade_classes: the ``school_grade_class`` records taught
        :param row: the ``school_curriculum_line_sub_subject`` record
        :param int hours: weekly hours of the sub subject
        :return: dict of ``manpower_planning_teaching`` values
        :rtype: dict
        """
        self.ensure_one()
        result = self._prepare_teaching_from_curriculum_data(line, grade_classes)
        result.update(
            {
                "sub_subject_id": row.sub_subject_id.id,
                "weekly_hours": hours,
            }
        )
        return result

    @api.depends("teaching_ids.sub_subject_id")
    def _compute_group_count_warning(self):
        """Recompute the warning also when a sub subject changes."""
        super()._compute_group_count_warning()

    def _get_group_count_planned(self, lines):
        """Count the groups once for a subject planned per sub subject.

        The sub subjects of a subject share its subject class groups. The
        lines of each subject, grade and sub subject are summed, and the
        subject and grade takes the largest of those sums. Lines without
        a sub subject are counted by the parent.

        :param lines: ``manpower_planning_teaching`` records of the load
            basis Subject Class Group, already filtered by the caller
        :return: planned number of groups per subject and grade; empty
            when there is no line
        :rtype: dict
        """
        result = super()._get_group_count_planned(
            lines.filtered(lambda r: not r.sub_subject_id)
        )
        sub_planned = {}
        for line in lines.filtered("sub_subject_id"):
            key = (line.subject_id, line.grade_id, line.sub_subject_id)
            sub_planned[key] = sub_planned.get(key, 0) + line.group_count
        for (subject, grade, _sub_subject), count in sub_planned.items():
            key = (subject, grade)
            result[key] = max(result.get(key, 0), count)
        return result
