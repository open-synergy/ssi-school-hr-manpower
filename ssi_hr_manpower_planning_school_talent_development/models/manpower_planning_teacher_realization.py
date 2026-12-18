# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, models


# Adds the realization of the achievement coaching to the teacher
# realization recap of the school manpower planning. The source is the
# same as the import of the achievement coaches: the open talent
# developments of the school and the academic year of the planning, the
# coaches that are teachers with an employee (external coaches are never
# imported), and the sessions that are not cancelled and that end after
# they start. The period is the term of the recap row, so the weekly
# hours are the hours of the sessions dated in the term divided by the
# number of weeks of the term, rounded to the nearest whole hour. The
# academic and the non-academic programs share one column.
class ManpowerPlanningTeacherRealization(models.Model):
    _name = "manpower_planning_teacher_realization"
    _inherit = ["manpower_planning_teacher_realization"]
    # Models the added source reads from, flushed before the view is
    # searched. It is merged with the dependencies of the base.
    _depends = {
        "school_talent_program": ["school_id"],
        "school_talent_development": [
            "program_id",
            "academic_year_id",
            "state",
        ],
        "school_talent_development_coach": [
            "development_id",
            "teacher_id",
        ],
        "school_talent_development_session": [
            "development_id",
            "date",
            "time_start",
            "time_end",
            "state",
        ],
    }

    @api.model
    def _get_source_queries(self):
        """Return the source queries with the achievement coaching hours.

        It adds one SELECT to the sources of the base. For every
        planning, term and employee, it sums the hours of the sessions
        that are not cancelled, end after they start and are dated
        within the term, of the open talent developments the employee
        coaches as a teacher. The sum is divided by the number of weeks
        of the term, that is its number of days divided by 7, and
        rounded to the nearest whole hour. A talent development counts
        once for the same employee, and the academic and the
        non-academic programs are added into the same column.

        :return: list of SQL SELECT strings, one per source
        :rtype: list
        """
        result = super()._get_source_queries()
        talent_query = """
        SELECT
            p.id AS planning_id,
            term.id AS academic_term_id,
            coach.employee_id AS employee_id,
            0::float AS teaching_plan_hours,
            0::float AS teaching_realization_hours,
            0::float AS homeroom_plan_hours,
            0::float AS homeroom_realization_hours,
            0::float AS picket_plan_hours,
            0::float AS picket_realization_hours,
            0::float AS extracurricular_plan_hours,
            0::float AS extracurricular_realization_hours,
            0::float AS binpres_plan_hours,
            ROUND((
                SUM(ses.time_end - ses.time_start)
                / ((term.date_end - term.date_start + 1) / 7.0)
            )::numeric)::float AS binpres_realization_hours,
            0::float AS other_plan_hours
        FROM manpower_planning p
        JOIN school_academic_term term ON term.year_id = p.academic_year_id
        JOIN school_talent_program prog ON prog.school_id = p.school_id
        JOIN school_talent_development dev
            ON dev.program_id = prog.id
            AND dev.academic_year_id = p.academic_year_id
            AND dev.state = 'open'
        JOIN (
            SELECT DISTINCT cch.development_id, tch.employee_id
            FROM school_talent_development_coach cch
            JOIN school_teacher tch ON tch.id = cch.teacher_id
            WHERE tch.employee_id IS NOT NULL
        ) coach ON coach.development_id = dev.id
        JOIN school_talent_development_session ses
            ON ses.development_id = dev.id
            AND ses.state != 'cancel'
            AND ses.time_end > ses.time_start
            AND ses.date BETWEEN term.date_start AND term.date_end
        GROUP BY p.id, term.id, coach.employee_id
        """
        return result + [talent_query]
