# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class ManpowerPlanningTeacherRealization(models.Model):
    """
    Read-only SQL view that recaps the weekly hours of every employee
    of a school manpower planning, plan against realization, per
    semester of the academic year of the planning. One row is one
    planning, one academic term and one employee. The hours are split
    into teaching, homeroom, picket, extracurricular, academic and
    non-academic coaching, and other additional duties. The core
    sources are the teaching lines and the additional assignment lines
    of the planning on the plan side, and the school teaching
    assignments and the open homerooms on the realization side. Other
    modules add the realization of their own duty type by extending
    the method that returns the source queries. The planning stays a
    plan: this view only reads.
    """

    _name = "manpower_planning_teacher_realization"
    _description = "Manpower Planning Teacher Realization"
    _auto = False
    _order = "planning_id, academic_term_id, employee_id"
    _rec_name = "employee_id"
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
            "employee_id",
            "final_weekly_hours",
        ],
        "manpower_planning_assignment": [
            "planning_id",
            "employee_id",
            "type_id",
            "category",
            "hour_basis",
            "final_hours",
            "date_start",
            "date_end",
        ],
        "manpower_planning_homeroom": [
            "planning_id",
            "academic_term_id",
            "employee_id",
            "hours",
        ],
        "manpower_planning_assignment_type": ["default_hours"],
        "school": [
            "teacher_mandatory_weekly_hours",
            "manpower_homeroom_type_id",
        ],
        "school_academic_term": ["year_id", "date_start", "date_end"],
        "school_homeroom": [
            "school_id",
            "academic_term_id",
            "teacher_id",
            "state",
        ],
        "school_teaching_assignment": ["state", "teacher_id"],
        "school_study_group": ["school_id", "academic_term_id", "state"],
        "school_teaching_assignment_line": [
            "assignment_id",
            "homeroom_id",
            "study_group_id",
            "role",
            "weekly_hours",
            "ended",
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
    employee_id = fields.Many2one(
        string="Employee",
        comodel_name="hr.employee",
        readonly=True,
        help="Employee the hours are recapped for.",
    )
    teaching_plan_hours = fields.Float(
        string="Teaching Plan Hours",
        readonly=True,
        help="Final weekly hours of the teaching lines of the planning "
        "that name the employee as teacher.",
    )
    teaching_realization_hours = fields.Float(
        string="Teaching Realization Hours",
        readonly=True,
        help="Weekly hours of the active main lines of the school "
        "teaching assignments of the employee in the term.",
    )
    homeroom_plan_hours = fields.Float(
        string="Homeroom Plan Hours",
        readonly=True,
        help="Final weekly hours of the homeroom teacher assignment "
        "lines of the employee that fall in the term.",
    )
    homeroom_realization_hours = fields.Float(
        string="Homeroom Realization Hours",
        readonly=True,
        help="Default hours of the homeroom teacher type of the school "
        "for every open homeroom of the term the employee leads.",
    )
    picket_plan_hours = fields.Float(
        string="Picket Plan Hours",
        readonly=True,
        help="Final weekly hours of the picket assignment lines of the "
        "employee that fall in the term.",
    )
    picket_realization_hours = fields.Float(
        string="Picket Realization Hours",
        readonly=True,
        help="Weekly picket hours actually done. It stays zero until a "
        "module that records the picket duty adds its source.",
    )
    extracurricular_plan_hours = fields.Float(
        string="Extracurricular Plan Hours",
        readonly=True,
        help="Final weekly hours of the extracurricular coach "
        "assignment lines of the employee that fall in the term.",
    )
    extracurricular_realization_hours = fields.Float(
        string="Extracurricular Realization Hours",
        readonly=True,
        help="Weekly extracurricular hours actually done. It stays zero "
        "until a module that records the activities adds its source.",
    )
    binpres_plan_hours = fields.Float(
        string="Coaching Plan Hours",
        readonly=True,
        help="Final weekly hours of the academic and non-academic "
        "achievement coaching assignment lines of the employee that "
        "fall in the term.",
    )
    binpres_realization_hours = fields.Float(
        string="Coaching Realization Hours",
        readonly=True,
        help="Weekly achievement coaching hours actually done. It stays "
        "zero until a module that records the coaching adds its source.",
    )
    other_plan_hours = fields.Float(
        string="Other Plan Hours",
        readonly=True,
        help="Final weekly hours of the other assignment lines of the "
        "employee that fall in the term. There is no realization of "
        "them.",
    )
    total_plan_hours = fields.Float(
        string="Total Plan Hours",
        readonly=True,
        help="Sum of all the plan hours of the employee in the term.",
    )
    total_realization_hours = fields.Float(
        string="Total Realization Hours",
        readonly=True,
        help="Sum of all the realization hours of the employee in the " "term.",
    )
    mandatory_weekly_hours = fields.Integer(
        string="Mandatory Weekly Hours",
        readonly=True,
        help="Teacher mandatory weekly hours of the school of the "
        "planning. It is zero for an employee who has no teaching "
        "realization in the term.",
    )
    lack_weekly_hours = fields.Float(
        string="Lacking Weekly Hours",
        readonly=True,
        help="Mandatory weekly hours minus the total realization hours, "
        "when positive. It is zero for an employee who has no teaching "
        "realization, and when the school has no mandatory hours.",
    )
    excess_weekly_hours = fields.Float(
        string="Excess Weekly Hours",
        readonly=True,
        help="Total realization hours minus the mandatory weekly hours, "
        "when positive. It is zero for an employee who has no teaching "
        "realization, and when the school has no mandatory hours.",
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
            employee
        """
        return "%s %s %s" % (
            self._select(),
            self._from(),
            self._group_by(),
        )

    @api.model
    def _get_source_queries(self):
        """Return the SELECT queries the recap rows are built from.

        Extension point: a module that records the realization of a
        duty type overrides this method, calls ``super()`` and appends
        its own SELECT. Every query must return exactly these columns,
        in this order: ``planning_id``, ``academic_term_id``,
        ``employee_id`` and then, all as float, ``teaching_plan_hours``,
        ``teaching_realization_hours``, ``homeroom_plan_hours``,
        ``homeroom_realization_hours``, ``picket_plan_hours``,
        ``picket_realization_hours``, ``extracurricular_plan_hours``,
        ``extracurricular_realization_hours``, ``binpres_plan_hours``,
        ``binpres_realization_hours`` and ``other_plan_hours``. A
        column that is not the concern of the query is filled with
        ``0::float``. The recap sums the rows per planning, term and
        employee, and only keeps the plannings that have a school and
        an academic year.

        :return: list of SQL SELECT strings, one per source
        :rtype: list
        """
        return [
            self._get_teaching_plan_query(),
            self._get_teaching_realization_query(),
            self._get_study_group_realization_query(),
            self._get_assignment_plan_query(),
            self._get_homeroom_plan_query(),
            self._get_homeroom_realization_query(),
        ]

    @api.model
    def _get_teaching_plan_query(self):
        """Return the source query of the planned teaching hours.

        The final weekly hours of a teaching line that has a teacher
        are copied into every term of the academic year of the
        planning.

        :return: SQL SELECT string following the hook contract
        :rtype: str
        """
        return """
        SELECT
            t.planning_id AS planning_id,
            term.id AS academic_term_id,
            t.employee_id AS employee_id,
            COALESCE(t.final_weekly_hours, 0)::float
                AS teaching_plan_hours,
            0::float AS teaching_realization_hours,
            0::float AS homeroom_plan_hours,
            0::float AS homeroom_realization_hours,
            0::float AS picket_plan_hours,
            0::float AS picket_realization_hours,
            0::float AS extracurricular_plan_hours,
            0::float AS extracurricular_realization_hours,
            0::float AS binpres_plan_hours,
            0::float AS binpres_realization_hours,
            0::float AS other_plan_hours
        FROM manpower_planning_teaching t
        JOIN manpower_planning tp ON tp.id = t.planning_id
        JOIN school_academic_term term ON term.year_id = tp.academic_year_id
        WHERE t.employee_id IS NOT NULL
        """

    @api.model
    def _get_teaching_realization_query(self):
        """Return the source query of the realized teaching hours.

        The weekly hours of the active main lines of the school
        teaching assignments, per term of the academic year of the
        planning. The assignments that are terminated or cancelled,
        the ended lines, the co-teaching lines and the cancelled
        homerooms are left out, the same definition as the teaching
        realization view.

        :return: SQL SELECT string following the hook contract
        :rtype: str
        """
        return """
        SELECT
            rp.id AS planning_id,
            h.academic_term_id AS academic_term_id,
            te.employee_id AS employee_id,
            0::float AS teaching_plan_hours,
            COALESCE(l.weekly_hours, 0)::float
                AS teaching_realization_hours,
            0::float AS homeroom_plan_hours,
            0::float AS homeroom_realization_hours,
            0::float AS picket_plan_hours,
            0::float AS picket_realization_hours,
            0::float AS extracurricular_plan_hours,
            0::float AS extracurricular_realization_hours,
            0::float AS binpres_plan_hours,
            0::float AS binpres_realization_hours,
            0::float AS other_plan_hours
        FROM manpower_planning rp
        JOIN school_academic_term rterm ON rterm.year_id = rp.academic_year_id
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
        JOIN school_teacher te ON te.id = a.teacher_id
        WHERE rp.school_id IS NOT NULL
            AND rp.academic_year_id IS NOT NULL
            AND te.employee_id IS NOT NULL
        """

    @api.model
    def _get_study_group_realization_query(self):
        """Return the source query of the teaching hours of the groups.

        The weekly hours of the active main lines of the subject class
        groups of the school, per term of the academic year of the
        planning, with the same active definition as the homeroom lines.

        :return: SQL SELECT string following the hook contract
        :rtype: str
        """
        return """
        SELECT
            rp.id AS planning_id,
            g.academic_term_id AS academic_term_id,
            te.employee_id AS employee_id,
            0::float AS teaching_plan_hours,
            COALESCE(l.weekly_hours, 0)::float
                AS teaching_realization_hours,
            0::float AS homeroom_plan_hours,
            0::float AS homeroom_realization_hours,
            0::float AS picket_plan_hours,
            0::float AS picket_realization_hours,
            0::float AS extracurricular_plan_hours,
            0::float AS extracurricular_realization_hours,
            0::float AS binpres_plan_hours,
            0::float AS binpres_realization_hours,
            0::float AS other_plan_hours
        FROM manpower_planning rp
        JOIN school_academic_term rterm ON rterm.year_id = rp.academic_year_id
        JOIN school_study_group g
            ON g.academic_term_id = rterm.id
            AND g.school_id = rp.school_id
            AND g.state != 'cancel'
        JOIN school_teaching_assignment_line l
            ON l.study_group_id = g.id
            AND l.role = 'main'
            AND l.ended IS NOT TRUE
        JOIN school_teaching_assignment a
            ON a.id = l.assignment_id
            AND a.state NOT IN ('terminate', 'cancel')
        JOIN school_teacher te ON te.id = a.teacher_id
        WHERE rp.school_id IS NOT NULL
            AND rp.academic_year_id IS NOT NULL
            AND te.employee_id IS NOT NULL
        """

    @api.model
    def _get_assignment_plan_query(self):
        """Return the source query of the planned additional hours.

        The final hours of an assignment line that has an employee and
        is counted per week. The line goes into every term of the
        academic year of the planning that overlaps its dates; a line
        without dates goes into all the terms. The hours are put in the
        column of the duty: picket, extracurricular, coaching, or
        other. The homeroom teacher plan is not an assignment line; it
        has its own source query.

        :return: SQL SELECT string following the hook contract
        :rtype: str
        """
        return """
        SELECT
            a.planning_id AS planning_id,
            term.id AS academic_term_id,
            a.employee_id AS employee_id,
            0::float AS teaching_plan_hours,
            0::float AS teaching_realization_hours,
            0::float AS homeroom_plan_hours,
            0::float AS homeroom_realization_hours,
            CASE WHEN a.category = 'picket'
                THEN COALESCE(a.final_hours, 0)::float ELSE 0::float
            END AS picket_plan_hours,
            0::float AS picket_realization_hours,
            CASE WHEN a.category = 'extracurricular'
                THEN COALESCE(a.final_hours, 0)::float ELSE 0::float
            END AS extracurricular_plan_hours,
            0::float AS extracurricular_realization_hours,
            CASE WHEN a.category IN (
                    'binpres_academic', 'binpres_non_academic'
                )
                THEN COALESCE(a.final_hours, 0)::float ELSE 0::float
            END AS binpres_plan_hours,
            0::float AS binpres_realization_hours,
            CASE WHEN a.category NOT IN (
                    'picket', 'extracurricular',
                    'binpres_academic', 'binpres_non_academic'
                )
                THEN COALESCE(a.final_hours, 0)::float ELSE 0::float
            END AS other_plan_hours
        FROM manpower_planning_assignment a
        JOIN manpower_planning ap ON ap.id = a.planning_id
        JOIN school_academic_term term
            ON term.year_id = ap.academic_year_id
            AND (a.date_start IS NULL OR term.date_end IS NULL
                OR a.date_start <= term.date_end)
            AND (a.date_end IS NULL OR term.date_start IS NULL
                OR a.date_end >= term.date_start)
        WHERE a.employee_id IS NOT NULL
            AND a.hour_basis = 'week'
        """

    @api.model
    def _get_homeroom_plan_query(self):
        """Return the source query of the planned homeroom hours.

        Every homeroom teacher line of the planning that has an
        employee puts its hours in the term of the line. The recap is
        per term, so the hours are not divided.

        :return: SQL SELECT string following the hook contract
        :rtype: str
        """
        return """
        SELECT
            ph.planning_id AS planning_id,
            ph.academic_term_id AS academic_term_id,
            ph.employee_id AS employee_id,
            0::float AS teaching_plan_hours,
            0::float AS teaching_realization_hours,
            COALESCE(ph.hours, 0)::float AS homeroom_plan_hours,
            0::float AS homeroom_realization_hours,
            0::float AS picket_plan_hours,
            0::float AS picket_realization_hours,
            0::float AS extracurricular_plan_hours,
            0::float AS extracurricular_realization_hours,
            0::float AS binpres_plan_hours,
            0::float AS binpres_realization_hours,
            0::float AS other_plan_hours
        FROM manpower_planning_homeroom ph
        WHERE ph.employee_id IS NOT NULL
        """

    @api.model
    def _get_homeroom_realization_query(self):
        """Return the source query of the realized homeroom hours.

        Every open homeroom of the school and of a term of the academic
        year of the planning counts the default hours of the homeroom
        teacher type of the school, for the employee of the teacher of
        the homeroom. A school without that type, and a homeroom whose
        teacher has no employee, add nothing.

        :return: SQL SELECT string following the hook contract
        :rtype: str
        """
        return """
        SELECT
            hp.id AS planning_id,
            h.academic_term_id AS academic_term_id,
            ht.employee_id AS employee_id,
            0::float AS teaching_plan_hours,
            0::float AS teaching_realization_hours,
            0::float AS homeroom_plan_hours,
            COALESCE(hty.default_hours, 0)::float
                AS homeroom_realization_hours,
            0::float AS picket_plan_hours,
            0::float AS picket_realization_hours,
            0::float AS extracurricular_plan_hours,
            0::float AS extracurricular_realization_hours,
            0::float AS binpres_plan_hours,
            0::float AS binpres_realization_hours,
            0::float AS other_plan_hours
        FROM manpower_planning hp
        JOIN school hs ON hs.id = hp.school_id
        JOIN manpower_planning_assignment_type hty
            ON hty.id = hs.manpower_homeroom_type_id
        JOIN school_academic_term hterm ON hterm.year_id = hp.academic_year_id
        JOIN school_homeroom h
            ON h.academic_term_id = hterm.id
            AND h.school_id = hp.school_id
            AND h.state = 'open'
        JOIN school_teacher ht ON ht.id = h.teacher_id
        WHERE hp.academic_year_id IS NOT NULL
            AND ht.employee_id IS NOT NULL
        """

    @api.model
    def _total_plan_sql(self):
        """Return the SQL expression of the total plan hours.

        :return: SQL fragment summing every plan column of one group
        """
        return """(
            SUM(w.teaching_plan_hours)
            + SUM(w.homeroom_plan_hours)
            + SUM(w.picket_plan_hours)
            + SUM(w.extracurricular_plan_hours)
            + SUM(w.binpres_plan_hours)
            + SUM(w.other_plan_hours)
        )"""

    @api.model
    def _total_realization_sql(self):
        """Return the SQL expression of the total realization hours.

        :return: SQL fragment summing every realization column of one
            group
        """
        return """(
            SUM(w.teaching_realization_hours)
            + SUM(w.homeroom_realization_hours)
            + SUM(w.picket_realization_hours)
            + SUM(w.extracurricular_realization_hours)
            + SUM(w.binpres_realization_hours)
        )"""

    @api.model
    def _mandatory_hours_sql(self):
        """Return the SQL expression of the mandatory weekly hours.

        :return: SQL fragment giving the school mandatory hours for an
            employee who has teaching realization, zero otherwise
        """
        return """(
            CASE WHEN SUM(w.teaching_realization_hours) > 0
                THEN COALESCE(s.teacher_mandatory_weekly_hours, 0)
                ELSE 0
            END
        )"""

    @api.model
    def _select(self):
        """Return the SELECT clause of the teacher realization view.

        :return: SQL fragment selecting the hours summed per employee
            and the lacking and excess hours
        """
        select_str = """
        SELECT
            ROW_NUMBER() OVER (
                ORDER BY w.planning_id, w.academic_term_id, w.employee_id
            ) AS id,
            w.planning_id AS planning_id,
            w.academic_term_id AS academic_term_id,
            w.employee_id AS employee_id,
            p.company_id AS company_id,
            p.school_id AS school_id,
            p.academic_year_id AS academic_year_id,
            p.user_id AS user_id,
            p.state AS state,
            SUM(w.teaching_plan_hours) AS teaching_plan_hours,
            SUM(w.teaching_realization_hours) AS teaching_realization_hours,
            SUM(w.homeroom_plan_hours) AS homeroom_plan_hours,
            SUM(w.homeroom_realization_hours) AS homeroom_realization_hours,
            SUM(w.picket_plan_hours) AS picket_plan_hours,
            SUM(w.picket_realization_hours) AS picket_realization_hours,
            SUM(w.extracurricular_plan_hours) AS extracurricular_plan_hours,
            SUM(w.extracurricular_realization_hours)
                AS extracurricular_realization_hours,
            SUM(w.binpres_plan_hours) AS binpres_plan_hours,
            SUM(w.binpres_realization_hours) AS binpres_realization_hours,
            SUM(w.other_plan_hours) AS other_plan_hours,
            %(total_plan)s AS total_plan_hours,
            %(total_real)s AS total_realization_hours,
            %(mandatory)s AS mandatory_weekly_hours,
            CASE WHEN SUM(w.teaching_realization_hours) > 0
                AND COALESCE(s.teacher_mandatory_weekly_hours, 0) > 0
                THEN GREATEST(
                    %(mandatory)s::float - %(total_real)s, 0::float
                )
                ELSE 0::float
            END AS lack_weekly_hours,
            CASE WHEN SUM(w.teaching_realization_hours) > 0
                AND COALESCE(s.teacher_mandatory_weekly_hours, 0) > 0
                THEN GREATEST(
                    %(total_real)s - %(mandatory)s::float, 0::float
                )
                ELSE 0::float
            END AS excess_weekly_hours
        """
        return select_str % {
            "total_plan": self._total_plan_sql(),
            "total_real": self._total_realization_sql(),
            "mandatory": self._mandatory_hours_sql(),
        }

    @api.model
    def _from(self):
        """Return the FROM clause of the teacher realization view.

        The inner query is the union of all the source queries of the
        hook, one row per source line, so the outer query only has to
        sum them per planning, term and employee.

        :return: SQL fragment joining the union to its planning and
            school
        """
        union_str = " UNION ALL ".join(self._get_source_queries())
        from_str = """
        FROM (
            %s
        ) w
        JOIN manpower_planning p ON p.id = w.planning_id
        LEFT JOIN school s ON s.id = p.school_id
        WHERE p.school_id IS NOT NULL
            AND p.academic_year_id IS NOT NULL
        """
        return from_str % union_str

    @api.model
    def _group_by(self):
        """Return the GROUP BY clause of the teacher realization view.

        :return: SQL fragment grouping per planning, term and employee
        """
        group_by_str = """
        GROUP BY
            w.planning_id,
            w.academic_term_id,
            w.employee_id,
            p.company_id,
            p.school_id,
            p.academic_year_id,
            p.user_id,
            p.state,
            s.teacher_mandatory_weekly_hours
        """
        return group_by_str
