# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


# Extends the curriculum line with the weekly hours the manpower planning
# uses. The planning counts a whole year of teaching, so it spreads the
# yearly hours over all the effective weeks of the grade and ignores
# blocks and intracurricular weeks, unlike ``weekly_hours`` of the line.
# Those hours can be split over the sub subjects of the line.
class SchoolCurriculumLine(models.Model):
    _inherit = "school_curriculum_line"

    def _get_manpower_weekly_hours(self):
        """Return the weekly hours of the line used by manpower planning.

        The intracurricular and co-curricular yearly hours are added and
        divided by all the effective weeks of the grade, rounded half-up
        to whole hours.

        :return: weekly hours for one class, 0 when the line has no
            yearly hours or the grade has no effective weeks
        :rtype: int
        """
        self.ensure_one()
        return self._yearly_to_weekly(
            self.intracurricular_yearly_hours + self.co_curricular_yearly_hours,
            self.curriculum_id._get_effective_weeks(self.grade_id),
        )

    def _split_manpower_weekly_hours(self):
        """Split the manpower weekly hours over the sub subject rows.

        Each row gets the manpower weekly hours of the line times its own
        weekly hours divided by the total of the rows. The hours are
        rounded down, then the remaining hours are given one by one to the
        rows with the largest remainder, ties broken by ``id``. The sum of
        the result is the manpower weekly hours of the line.

        :return: dict of ``school_curriculum_line_sub_subject`` record to
            integer weekly hours; a row may get 0; empty when the line has
            no sub subject hours
        :rtype: dict
        """
        self.ensure_one()
        rows = self.sub_subject_ids.sorted("id")
        total = sum(rows.mapped("weekly_hours"))
        if not total:
            return {}
        hours = self._get_manpower_weekly_hours()
        quotas = {row: divmod(hours * row.weekly_hours, total) for row in rows}
        result = {row: quotas[row][0] for row in rows}
        rest = hours - sum(result.values())
        by_remainder = sorted(rows, key=lambda r: (-quotas[r][1], r.id))
        for row in by_remainder[:rest]:
            result[row] += 1
        return result
