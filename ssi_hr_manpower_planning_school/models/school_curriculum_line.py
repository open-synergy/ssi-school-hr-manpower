# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


# Extends the curriculum line with the weekly hours the manpower planning
# uses. The planning counts a whole year of teaching, so it spreads the
# yearly hours over all the effective weeks of the grade and ignores
# blocks and intracurricular weeks, unlike ``weekly_hours`` of the line.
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
