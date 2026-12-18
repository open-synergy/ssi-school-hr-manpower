# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class ManpowerPlanningHomeroomRealization(models.Model):
    """
    Read-only SQL view that compares the homeroom teacher plan of a
    school manpower planning with the homerooms of the school. One row
    is one planning, one academic term of the academic year of the
    planning and one class. The plan side comes from the homeroom
    teacher lines of the planning; the realization side comes from the
    homerooms of the same school and term that are not cancelled. A
    homeroom without a plan line gets its own row. The planning stays
    a plan: this view only reads the homerooms and never writes back.
    """

    _name = "manpower_planning_homeroom_realization"
    _description = "Manpower Planning Homeroom Realization"
    _auto = False
    _order = "planning_id, academic_term_id, grade_id, grade_class_id"
    _rec_name = "grade_class_id"
    # Models the view reads from, flushed before the view is searched.
    _depends = {
        "manpower_planning": [
            "company_id",
            "user_id",
            "school_id",
            "academic_year_id",
            "state",
        ],
        "manpower_planning_homeroom": [
            "planning_id",
            "academic_term_id",
            "grade_id",
            "grade_class_id",
            "employee_id",
        ],
        "school_academic_term": ["year_id"],
        "school_homeroom": [
            "school_id",
            "academic_term_id",
            "grade_id",
            "grade_class_id",
            "teacher_id",
            "state",
        ],
        "school_teacher": ["employee_id"],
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
    grade_id = fields.Many2one(
        string="Grade",
        comodel_name="school_grade",
        readonly=True,
        help="Grade of the class.",
    )
    grade_class_id = fields.Many2one(
        string="Class",
        comodel_name="school_grade_class",
        readonly=True,
        help="Class the homeroom teacher is planned or assigned for.",
    )
    plan_line_id = fields.Many2one(
        string="Homeroom Teacher Plan",
        comodel_name="manpower_planning_homeroom",
        readonly=True,
        help="Homeroom teacher line of the planning that plans this "
        "class and term. Empty when the class is not planned.",
    )
    plan_employee_id = fields.Many2one(
        string="Planned Teacher",
        comodel_name="hr.employee",
        readonly=True,
        help="Employee planned as homeroom teacher. Empty when the "
        "line is vacant or the class is not planned.",
    )
    homeroom_id = fields.Many2one(
        string="Homeroom",
        comodel_name="school_homeroom",
        readonly=True,
        help="School homeroom of this class and term that is not "
        "cancelled. Empty when no homeroom exists yet.",
    )
    homeroom_state = fields.Selection(
        string="Homeroom State",
        selection=[
            ("draft", "Draft"),
            ("confirm", "Waiting for Approval"),
            ("reject", "Rejected"),
            ("open", "On Progress"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
        ],
        readonly=True,
        help="State of the school homeroom. Empty when no homeroom " "exists yet.",
    )
    realization_employee_id = fields.Many2one(
        string="Actual Teacher",
        comodel_name="hr.employee",
        readonly=True,
        help="Employee of the homeroom teacher of the school homeroom. "
        "Empty when the homeroom has no teacher.",
    )
    realization_state = fields.Selection(
        string="Status",
        selection=[
            ("unplanned", "Homeroom Without Plan"),
            ("vacant", "Vacant Plan"),
            ("not_applied", "Not Applied"),
            ("teacher_changed", "Teacher Changed"),
            ("match", "Match"),
        ],
        readonly=True,
        help="Result of the comparison, the first matching rule wins: "
        "Homeroom Without Plan, a homeroom exists but the class is not "
        "planned; Vacant Plan, the planned line has no employee; Not "
        "Applied, the class is planned but has no homeroom; Teacher "
        "Changed, another employee leads the homeroom; Match, the "
        "planned employee leads the homeroom.",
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
            class
        """
        return "%s %s %s" % (
            self._select(),
            self._from(),
            self._where(),
        )

    @api.model
    def _select(self):
        """Return the SELECT clause of the homeroom realization view.

        :return: SQL fragment selecting the plan side, the homeroom
            side and the comparison status
        """
        return """
        SELECT
            ROW_NUMBER() OVER (
                ORDER BY
                    COALESCE(pl.planning_id, re.planning_id),
                    COALESCE(pl.academic_term_id, re.academic_term_id),
                    COALESCE(pl.grade_class_id, re.grade_class_id),
                    re.homeroom_id
            ) AS id,
            p.id AS planning_id,
            COALESCE(pl.academic_term_id, re.academic_term_id)
                AS academic_term_id,
            COALESCE(pl.grade_id, re.grade_id) AS grade_id,
            COALESCE(pl.grade_class_id, re.grade_class_id)
                AS grade_class_id,
            pl.plan_line_id AS plan_line_id,
            pl.plan_employee_id AS plan_employee_id,
            re.homeroom_id AS homeroom_id,
            re.homeroom_state AS homeroom_state,
            re.employee_id AS realization_employee_id,
            %s AS realization_state,
            p.company_id AS company_id,
            p.school_id AS school_id,
            p.academic_year_id AS academic_year_id,
            p.user_id AS user_id,
            p.state AS state
        """ % (
            self._realization_state_sql()
        )

    @api.model
    def _realization_state_sql(self):
        """Return the SQL expression of the realization status.

        :return: SQL CASE fragment, the first matching rule wins
        """
        return """CASE
            WHEN pl.plan_line_id IS NULL THEN 'unplanned'
            WHEN pl.plan_employee_id IS NULL THEN 'vacant'
            WHEN re.homeroom_id IS NULL THEN 'not_applied'
            WHEN re.employee_id IS DISTINCT FROM pl.plan_employee_id
                THEN 'teacher_changed'
            ELSE 'match'
        END"""

    @api.model
    def _from(self):
        """Return the FROM clause of the homeroom realization view.

        The plan side has one row per homeroom teacher line of a
        planning that has a school and an academic year. The homeroom
        side has one row per homeroom of the school that is not
        cancelled, in the terms of the academic year of the planning.
        Both sides are joined on the planning, term and class, keeping
        the rows that have no counterpart.

        :return: SQL fragment joining the plan and the homerooms
        """
        return """
        FROM (
            SELECT
                ph.planning_id AS planning_id,
                ph.academic_term_id AS academic_term_id,
                ph.grade_id AS grade_id,
                ph.grade_class_id AS grade_class_id,
                ph.id AS plan_line_id,
                ph.employee_id AS plan_employee_id
            FROM manpower_planning_homeroom ph
            JOIN manpower_planning pp ON pp.id = ph.planning_id
            WHERE pp.school_id IS NOT NULL
                AND pp.academic_year_id IS NOT NULL
        ) pl
        FULL OUTER JOIN (
            SELECT
                rp.id AS planning_id,
                h.academic_term_id AS academic_term_id,
                h.grade_id AS grade_id,
                h.grade_class_id AS grade_class_id,
                h.id AS homeroom_id,
                h.state AS homeroom_state,
                te.employee_id AS employee_id
            FROM manpower_planning rp
            JOIN school_academic_term rterm
                ON rterm.year_id = rp.academic_year_id
            JOIN school_homeroom h
                ON h.academic_term_id = rterm.id
                AND h.school_id = rp.school_id
                AND h.state != 'cancel'
            LEFT JOIN school_teacher te ON te.id = h.teacher_id
            WHERE rp.school_id IS NOT NULL
                AND rp.academic_year_id IS NOT NULL
        ) re
            ON re.planning_id = pl.planning_id
            AND re.academic_term_id = pl.academic_term_id
            AND re.grade_class_id = pl.grade_class_id
        JOIN manpower_planning p
            ON p.id = COALESCE(pl.planning_id, re.planning_id)
        """

    @api.model
    def _where(self):
        """Return the WHERE clause of the homeroom realization view.

        :return: SQL fragment keeping only the plannings that have a
            school and an academic year
        """
        return """
        WHERE p.school_id IS NOT NULL
            AND p.academic_year_id IS NOT NULL
        """
