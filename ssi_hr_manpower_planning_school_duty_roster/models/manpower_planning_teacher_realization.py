# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, models


# Adds the realization of the picket duty to the teacher realization
# recap of the school manpower planning. The source is the same as the
# import of the duty roster: the lines of the duty rosters that are not
# cancelled, for the school and the academic year of the planning, with
# the duty days per week times the daily hours as the weekly hours. A
# vacant line has no employee, so it has no realization.
class ManpowerPlanningTeacherRealization(models.Model):
    _name = "manpower_planning_teacher_realization"
    _inherit = ["manpower_planning_teacher_realization"]
    # Models the added source reads from, flushed before the view is
    # searched. It is merged with the dependencies of the base.
    _depends = {
        "school_duty_roster": ["school_id", "academic_year_id", "state"],
        "school_duty_roster_line": [
            "roster_id",
            "employee_id",
            "is_vacant",
            "daily_hours",
            "weekly_duty_days",
            "date_start",
            "date_end",
        ],
    }

    @api.model
    def _get_source_queries(self):
        """Return the source queries with the picket realization.

        It adds one SELECT to the sources of the base. A line of a duty
        roster that is not cancelled and is not vacant is counted, in
        every term of the academic year of the planning that overlaps
        its dates; an empty date is open on its side. The hours are the
        duty days per week times the daily hours of the line.

        :return: list of SQL SELECT strings, one per source
        :rtype: list
        """
        result = super()._get_source_queries()
        picket_query = """
        SELECT
            p.id AS planning_id,
            term.id AS academic_term_id,
            rl.employee_id AS employee_id,
            0::float AS teaching_plan_hours,
            0::float AS teaching_realization_hours,
            0::float AS homeroom_plan_hours,
            0::float AS homeroom_realization_hours,
            0::float AS picket_plan_hours,
            (
                COALESCE(rl.weekly_duty_days, 0)
                * COALESCE(rl.daily_hours, 0)
            )::float AS picket_realization_hours,
            0::float AS extracurricular_plan_hours,
            0::float AS extracurricular_realization_hours,
            0::float AS binpres_plan_hours,
            0::float AS binpres_realization_hours,
            0::float AS other_plan_hours
        FROM school_duty_roster_line rl
        JOIN school_duty_roster r ON r.id = rl.roster_id
        JOIN manpower_planning p
            ON p.school_id = r.school_id
            AND p.academic_year_id = r.academic_year_id
        JOIN school_academic_term term ON term.year_id = p.academic_year_id
        WHERE r.state != 'cancel'
            AND COALESCE(rl.is_vacant, false) = false
            AND rl.employee_id IS NOT NULL
            AND (
                rl.date_start IS NULL
                OR term.date_end IS NULL
                OR rl.date_start <= term.date_end
            )
            AND (
                rl.date_end IS NULL
                OR term.date_start IS NULL
                OR rl.date_end >= term.date_start
            )
        """
        return result + [picket_query]
