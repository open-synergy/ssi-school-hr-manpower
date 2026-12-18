# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, models


# Adds the realization of the extracurricular coaching to the teacher
# realization recap of the school manpower planning. The source is the
# same as the import of the extracurricular coaches: the open and done
# offerings of the school and the academic year of the planning, the
# instructors that are teachers with an employee (external instructors
# are never imported), and the sessions that are not cancelled. The
# period is the term of the recap row, so the weekly hours are the hours
# of the sessions dated in the term divided by the number of weeks of
# the term, rounded to the nearest whole hour.
class ManpowerPlanningTeacherRealization(models.Model):
    _name = "manpower_planning_teacher_realization"
    _inherit = ["manpower_planning_teacher_realization"]
    # Models the added source reads from, flushed before the view is
    # searched. It is merged with the dependencies of the base.
    _depends = {
        "school_extracurricular_offering": [
            "school_id",
            "academic_year_id",
            "state",
        ],
        "school_extracurricular_offering_instructor": [
            "offering_id",
            "teacher_id",
        ],
        "school_extracurricular_session": [
            "offering_id",
            "date",
            "time_start",
            "time_end",
            "state",
        ],
    }

    @api.model
    def _get_source_queries(self):
        """Return the source queries with the extracurricular hours.

        It adds one SELECT to the sources of the base. For every
        planning, term and employee, it sums the hours of the sessions
        that are not cancelled and are dated within the term, of the
        open and done offerings the employee coaches as a teacher. The
        sum is divided by the number of weeks of the term, that is its
        number of days divided by 7, and rounded to the nearest whole
        hour. An employee that coaches several offerings gets the sum
        of them; an offering counts once for the same employee.

        :return: list of SQL SELECT strings, one per source
        :rtype: list
        """
        result = super()._get_source_queries()
        extracurricular_query = """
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
            ROUND((
                SUM(ses.time_end - ses.time_start)
                / ((term.date_end - term.date_start + 1) / 7.0)
            )::numeric)::float AS extracurricular_realization_hours,
            0::float AS binpres_plan_hours,
            0::float AS binpres_realization_hours,
            0::float AS other_plan_hours
        FROM manpower_planning p
        JOIN school_academic_term term ON term.year_id = p.academic_year_id
        JOIN school_extracurricular_offering off
            ON off.school_id = p.school_id
            AND off.academic_year_id = p.academic_year_id
            AND off.state IN ('open', 'done')
        JOIN (
            SELECT DISTINCT ins.offering_id, tch.employee_id
            FROM school_extracurricular_offering_instructor ins
            JOIN school_teacher tch ON tch.id = ins.teacher_id
            WHERE tch.employee_id IS NOT NULL
        ) coach ON coach.offering_id = off.id
        JOIN school_extracurricular_session ses
            ON ses.offering_id = off.id
            AND ses.state != 'cancelled'
            AND ses.date BETWEEN term.date_start AND term.date_end
        GROUP BY p.id, term.id, coach.employee_id
        """
        return result + [extracurricular_query]
