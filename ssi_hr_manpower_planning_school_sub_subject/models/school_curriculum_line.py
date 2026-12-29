# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class SchoolCurriculumLine(models.Model):
    # Split the manpower weekly hours of a curriculum line over its sub
    # subjects.

    _name = "school_curriculum_line"
    _inherit = "school_curriculum_line"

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
