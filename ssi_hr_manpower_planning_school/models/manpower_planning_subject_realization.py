# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class ManpowerPlanningSubjectRealization(models.Model):
    """
    Read-only SQL view that compares the teacher need of every subject
    of a school manpower planning, plan against realization, per
    semester of the academic year of the planning. One row is one
    planning, one academic term and one subject. The plan side is the
    sum of the final weekly hours of the teaching lines of the subject;
    the realization side is the sum of the weekly hours of the active
    main lines of the school teaching assignments. Each side is divided
    by the teacher mandatory weekly hours of the school to give the
    number of teachers needed; it is zero when the school has no
    mandatory hours. The planning stays a plan: this view only reads.
    """

    _name = "manpower_planning_subject_realization"
    _description = "Manpower Planning Subject Realization"
    _auto = False
    _order = "planning_id, academic_term_id, subject_id"
    _rec_name = "subject_id"
    # Models the view reads from, flushed before the view is searched.
    _depends = {
        "manpower_planning": [
            "company_id",
            "user_id",
            "school_id",
            "academic_year_id",
            "state",
        ],
        "manpower_planning_teaching": [
            "planning_id",
            "subject_id",
            "final_weekly_hours",
        ],
        "school": ["teacher_mandatory_weekly_hours"],
        "school_academic_term": ["year_id"],
        "school_homeroom": ["school_id", "academic_term_id", "state"],
        "school_teaching_assignment": ["state"],
        "school_study_group": ["school_id", "academic_term_id", "state"],
        "school_teaching_assignment_line": [
            "assignment_id",
            "homeroom_id",
            "study_group_id",
            "subject_id",
            "role",
            "weekly_hours",
            "ended",
        ],
    }

    planning_id = fields.Many2one(
        string="# Manpower Planning",
        comodel_name="manpower_planning",
        readonly=True,
        help="Manpower planning document the row belongs to.",
    )
    academic_term_id = fields.Many2one(
        string="Academic Term",
        comodel_name="school_academic_term",
        readonly=True,
        help="Semester of the academic year of the planning.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        readonly=True,
        help="Subject that is planned or actually taught.",
    )
    plan_weekly_hours = fields.Float(
        string="Plan Weekly Hours",
        readonly=True,
        help="Sum of the final weekly hours of the teaching lines of "
        "the subject in the planning.",
    )
    realization_weekly_hours = fields.Float(
        string="Realization Weekly Hours",
        readonly=True,
        help="Sum of the weekly hours of the active main lines of the "
        "school teaching assignments that teach the subject in the "
        "term.",
    )
    mandatory_weekly_hours = fields.Integer(
        string="Mandatory Weekly Hours",
        readonly=True,
        help="Teacher mandatory weekly hours of the school of the "
        "planning. It is zero when the school has not set it.",
    )
    plan_teacher_need = fields.Float(
        string="Plan Teacher Need",
        digits=(16, 2),
        readonly=True,
        help="Plan weekly hours divided by the mandatory weekly hours. "
        "It is zero when the school has no mandatory weekly hours.",
    )
    realization_teacher_need = fields.Float(
        string="Realization Teacher Need",
        digits=(16, 2),
        readonly=True,
        help="Realization weekly hours divided by the mandatory weekly "
        "hours. It is zero when the school has no mandatory weekly "
        "hours.",
    )
    difference_teacher_need = fields.Float(
        string="Difference Teacher Need",
        digits=(16, 2),
        readonly=True,
        help="Realization teacher need minus the plan teacher need.",
    )
    company_id = fields.Many2one(
        string="Company",
        comodel_name="res.company",
        readonly=True,
        help="Company of the manpower planning.",
    )
    school_id = fields.Many2one(
        string="School",
        comodel_name="school",
        readonly=True,
        help="School of the manpower planning.",
    )
    academic_year_id = fields.Many2one(
        string="Academic Year",
        comodel_name="school_academic_year",
        readonly=True,
        help="Academic year of the manpower planning.",
    )
    user_id = fields.Many2one(
        string="Responsible",
        comodel_name="res.users",
        readonly=True,
        help="User responsible for the manpower planning.",
    )
    state = fields.Selection(
        string="State",
        selection=[
            ("draft", "Draft"),
            ("confirm", "Waiting for Approval"),
            ("reject", "Rejected"),
            ("open", "On Progress"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
        ],
        readonly=True,
        help="State of the manpower planning.",
    )

    @property
    def _table_query(self):
        """Return the SQL query that backs this view model.

        :return: SQL string selecting one row per planning, term and
            subject
        """
        return "%s %s %s" % (
            self._select(),
            self._from(),
            self._group_by(),
        )

    @api.model
    def _select(self):
        """Return the SELECT clause of the subject realization view.

        :return: SQL fragment selecting the hours summed per subject
            and the teacher need of both sides
        """
        select_str = """
        SELECT
            ROW_NUMBER() OVER (
                ORDER BY w.planning_id, w.academic_term_id, w.subject_id
            ) AS id,
            w.planning_id AS planning_id,
            w.academic_term_id AS academic_term_id,
            w.subject_id AS subject_id,
            p.company_id AS company_id,
            p.school_id AS school_id,
            p.academic_year_id AS academic_year_id,
            p.user_id AS user_id,
            p.state AS state,
            SUM(w.plan_hours) AS plan_weekly_hours,
            SUM(w.realization_hours) AS realization_weekly_hours,
            COALESCE(s.teacher_mandatory_weekly_hours, 0)
                AS mandatory_weekly_hours,
            CASE WHEN COALESCE(s.teacher_mandatory_weekly_hours, 0) > 0
                THEN SUM(w.plan_hours)::float
                    / s.teacher_mandatory_weekly_hours
                ELSE 0::float
            END AS plan_teacher_need,
            CASE WHEN COALESCE(s.teacher_mandatory_weekly_hours, 0) > 0
                THEN SUM(w.realization_hours)::float
                    / s.teacher_mandatory_weekly_hours
                ELSE 0::float
            END AS realization_teacher_need,
            CASE WHEN COALESCE(s.teacher_mandatory_weekly_hours, 0) > 0
                THEN (SUM(w.realization_hours)::float
                    - SUM(w.plan_hours)::float)
                    / s.teacher_mandatory_weekly_hours
                ELSE 0::float
            END AS difference_teacher_need
        """
        return select_str

    @api.model
    def _from(self):
        """Return the FROM clause of the subject realization view.

        The inner query unions the plan rows, the teaching lines copied
        into every term of the academic year of the planning, and the
        realization rows, the active main assignment lines of the
        school in a term of that year, of homerooms and of subject class
        groups. The outer query sums them per
        planning, term and subject, so a subject that is only planned or
        only assigned still has its row. The assignments that are
        terminated or cancelled, the ended lines, the co-teaching lines
        and the cancelled homerooms are left out.

        :return: SQL fragment joining the union to its planning and
            school
        """
        from_str = """
        FROM (
            SELECT
                t.planning_id AS planning_id,
                term.id AS academic_term_id,
                t.subject_id AS subject_id,
                COALESCE(t.final_weekly_hours, 0)::float AS plan_hours,
                0::float AS realization_hours
            FROM manpower_planning_teaching t
            JOIN manpower_planning tp ON tp.id = t.planning_id
            JOIN school_academic_term term
                ON term.year_id = tp.academic_year_id
            UNION ALL
            SELECT
                rp.id AS planning_id,
                h.academic_term_id AS academic_term_id,
                l.subject_id AS subject_id,
                0::float AS plan_hours,
                COALESCE(l.weekly_hours, 0)::float AS realization_hours
            FROM manpower_planning rp
            JOIN school_academic_term rterm
                ON rterm.year_id = rp.academic_year_id
            JOIN school_homeroom h
                ON h.academic_term_id = rterm.id
                AND h.school_id = rp.school_id
                AND h.state != 'cancel'
            JOIN school_teaching_assignment_line l
                ON l.homeroom_id = h.id
                AND l.role = 'main'
                AND l.ended IS NOT TRUE
            JOIN school_teaching_assignment a
                ON a.id = l.assignment_id
                AND a.state NOT IN ('terminate', 'cancel')
            WHERE rp.school_id IS NOT NULL
                AND rp.academic_year_id IS NOT NULL
            UNION ALL
            SELECT
                gp.id AS planning_id,
                g.academic_term_id AS academic_term_id,
                gl.subject_id AS subject_id,
                0::float AS plan_hours,
                COALESCE(gl.weekly_hours, 0)::float AS realization_hours
            FROM manpower_planning gp
            JOIN school_academic_term gterm
                ON gterm.year_id = gp.academic_year_id
            JOIN school_study_group g
                ON g.academic_term_id = gterm.id
                AND g.school_id = gp.school_id
                AND g.state != 'cancel'
            JOIN school_teaching_assignment_line gl
                ON gl.study_group_id = g.id
                AND gl.role = 'main'
                AND gl.ended IS NOT TRUE
            JOIN school_teaching_assignment ga
                ON ga.id = gl.assignment_id
                AND ga.state NOT IN ('terminate', 'cancel')
            WHERE gp.school_id IS NOT NULL
                AND gp.academic_year_id IS NOT NULL
        ) w
        JOIN manpower_planning p ON p.id = w.planning_id
        LEFT JOIN school s ON s.id = p.school_id
        WHERE p.school_id IS NOT NULL
            AND p.academic_year_id IS NOT NULL
        """
        return from_str

    @api.model
    def _group_by(self):
        """Return the GROUP BY clause of the subject realization view.

        :return: SQL fragment grouping per planning, term and subject
        """
        group_by_str = """
        GROUP BY
            w.planning_id,
            w.academic_term_id,
            w.subject_id,
            p.company_id,
            p.school_id,
            p.academic_year_id,
            p.user_id,
            p.state,
            s.teacher_mandatory_weekly_hours
        """
        return group_by_str
