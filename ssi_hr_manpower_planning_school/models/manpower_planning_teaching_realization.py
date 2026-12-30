# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class ManpowerPlanningTeachingRealization(models.Model):
    """
    Read-only SQL view that compares the teaching plan of a school
    manpower planning with the teaching actually assigned. One row is
    one planning, one academic term of the academic year of the
    planning, one subject, sub subject and class, or, for subject class
    groups, one subject, sub subject and grade. The plan side comes from the
    teaching lines of the planning; the realization side comes from the
    active main lines of the school teaching assignments of the same
    school and term. The planning stays a plan: this view only reads
    the assignments and never writes back to the planning. The plan and
    the realization match on the subject and on the sub subject, an empty
    sub subject matching an empty sub subject.
    """

    _name = "manpower_planning_teaching_realization"
    _description = "Manpower Planning Teaching Realization"
    _auto = False
    _order = "planning_id, academic_term_id, subject_id, grade_class_id"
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
            "sub_subject_id",
            "grade_id",
            "grade_class_ids",
            "weekly_hours",
            "employee_id",
            "teaching_assignment_line_ids",
            "load_basis",
            "group_count",
        ],
        "school_study_group": [
            "school_id",
            "academic_term_id",
            "grade_id",
            "state",
        ],
        "school_academic_term": ["year_id"],
        "school_homeroom": [
            "school_id",
            "academic_term_id",
            "grade_id",
            "grade_class_id",
            "state",
        ],
        "school_teaching_assignment": ["state", "teacher_id"],
        "school_teaching_assignment_line": [
            "assignment_id",
            "homeroom_id",
            "study_group_id",
            "subject_id",
            "sub_subject_id",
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
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        readonly=True,
        help="Subject that is planned or actually taught.",
    )
    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        readonly=True,
        help="Part of the subject that is planned or actually taught.",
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
        help="Class the subject is planned or actually taught in.",
    )
    plan_teaching_id = fields.Many2one(
        string="Teaching Assignment Plan",
        comodel_name="manpower_planning_teaching",
        readonly=True,
        help="Teaching line of the planning that plans this class and "
        "subject. Empty when the teaching is not planned.",
    )
    plan_employee_id = fields.Many2one(
        string="Planned Teacher",
        comodel_name="hr.employee",
        readonly=True,
        help="Teacher of the teaching line of the planning. Empty when "
        "the line is vacant or the teaching is not planned.",
    )
    realization_line_id = fields.Many2one(
        string="Teaching Assignment Line",
        comodel_name="school_teaching_assignment_line",
        readonly=True,
        help="Active main line of the school teaching assignments that "
        "teaches this class and subject in the term. Empty when "
        "nothing is assigned.",
    )
    realization_employee_id = fields.Many2one(
        string="Actual Teacher",
        comodel_name="hr.employee",
        readonly=True,
        help="Employee of the teacher of the assignment line. Empty "
        "when nothing is assigned.",
    )
    plan_weekly_hours = fields.Integer(
        string="Planned Hours",
        readonly=True,
        help="Weekly hours per class of the teaching line of the "
        "planning. It is zero when the teaching is not planned.",
    )
    realization_weekly_hours = fields.Integer(
        string="Actual Hours",
        readonly=True,
        help="Weekly hours of the assignment line. It is zero when "
        "nothing is assigned.",
    )
    difference_weekly_hours = fields.Integer(
        string="Difference",
        readonly=True,
        help="Actual hours minus the planned hours.",
    )
    plan_group_count = fields.Integer(
        string="Planned Groups",
        readonly=True,
        help="Number of subject class groups the planning plans for the "
        "subject and grade. It is zero on a class row.",
    )
    realization_group_count = fields.Integer(
        string="Actual Groups",
        readonly=True,
        help="Number of subject class groups of the term that have an "
        "active main teacher. It is zero on a class row.",
    )
    is_generated = fields.Boolean(
        string="Generated",
        readonly=True,
        help="Checked when the assignment line was generated from the "
        "teaching line of the planning.",
    )
    realization_state = fields.Selection(
        string="Status",
        selection=[
            ("vacant", "Vacant Plan"),
            ("unplanned", "Unplanned"),
            ("not_realized", "Not Realized"),
            ("teacher_changed", "Teacher Changed"),
            ("hours_changed", "Hours Changed"),
            ("group_count_changed", "Group Count Changed"),
            ("match", "Match"),
        ],
        readonly=True,
        help="Result of the comparison, the first matching rule wins: "
        "Vacant Plan, the planned line has no teacher; Unplanned, "
        "assigned but not planned; Not Realized, planned but not "
        "assigned; Group Count Changed, the number of groups with a main "
        "teacher differs from the planned number; Teacher Changed, "
        "another employee teaches; Hours Changed, the weekly hours "
        "differ; Match, nothing differs.",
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

        The sub subject is part of the row order so that the ``id`` of the
        rows of one subject and class stays stable.

        :return: SQL string selecting one row per planning, term,
            subject, sub subject and class, followed by one row per
            planning, term, subject, sub subject and grade of the subject
            class groups
        """
        query = """
        SELECT
            ROW_NUMBER() OVER (
                ORDER BY
                    u.planning_id,
                    u.academic_term_id,
                    u.subject_id,
                    u.sub_subject_id,
                    u.grade_class_id,
                    u.grade_id,
                    u.realization_line_id
            ) AS id,
            u.*
        FROM (
            (%s %s %s)
            UNION ALL
            (%s)
        ) u
        """
        return query % (
            self._select(),
            self._from(),
            self._where(),
            self._group_query(),
        )

    @api.model
    def _select(self):
        """Return the SELECT clause of the realization view.

        :return: SQL fragment selecting the plan side, the realization
            side and the comparison status
        """
        select_str = """
        SELECT
            p.id AS planning_id,
            COALESCE(pl.academic_term_id, re.academic_term_id)
                AS academic_term_id,
            COALESCE(pl.subject_id, re.subject_id) AS subject_id,
            COALESCE(pl.grade_id, re.grade_id) AS grade_id,
            COALESCE(pl.grade_class_id, re.grade_class_id)
                AS grade_class_id,
            pl.plan_teaching_id AS plan_teaching_id,
            pl.plan_employee_id AS plan_employee_id,
            re.line_id AS realization_line_id,
            re.employee_id AS realization_employee_id,
            COALESCE(pl.weekly_hours, 0) AS plan_weekly_hours,
            COALESCE(re.weekly_hours, 0) AS realization_weekly_hours,
            COALESCE(re.weekly_hours, 0) - COALESCE(pl.weekly_hours, 0)
                AS difference_weekly_hours,
            0 AS plan_group_count,
            0 AS realization_group_count,
            COALESCE((
                SELECT TRUE
                FROM %(rel_table)s rel
                WHERE rel.teaching_id = pl.plan_teaching_id
                    AND rel.assignment_line_id = re.line_id
                LIMIT 1
            ), FALSE) AS is_generated,
            %(state)s AS realization_state,
            p.company_id AS company_id,
            p.school_id AS school_id,
            p.academic_year_id AS academic_year_id,
            p.user_id AS user_id,
            p.state AS state,
            COALESCE(pl.sub_subject_id, re.sub_subject_id) AS sub_subject_id
        """
        return select_str % {
            "rel_table": "manpower_planning_teaching_assignment_line_rel",
            "state": self._realization_state_sql(),
        }

    @api.model
    def _realization_state_sql(self):
        """Return the SQL expression of the realization status.

        :return: SQL CASE fragment, the first matching rule wins
        """
        return """CASE
            WHEN pl.plan_teaching_id IS NOT NULL
                AND pl.plan_employee_id IS NULL THEN 'vacant'
            WHEN pl.plan_teaching_id IS NULL THEN 'unplanned'
            WHEN re.line_id IS NULL THEN 'not_realized'
            WHEN re.employee_id IS DISTINCT FROM pl.plan_employee_id
                THEN 'teacher_changed'
            WHEN re.weekly_hours != pl.weekly_hours THEN 'hours_changed'
            ELSE 'match'
        END"""

    @api.model
    def _from(self):
        """Return the FROM clause of the realization view.

        The plan side has one row per class of a teaching line and per
        term of the academic year of the planning. The realization side
        has one row per active main assignment line of the school and
        the terms of that academic year. Both sides are joined on the
        planning, term, subject, sub subject and class, keeping the rows
        that have no counterpart; 0 stands for an empty sub subject. The
        name of the table of the classes relation is read from the field,
        not guessed.

        :return: SQL fragment joining the plan and the realization
        """
        field = self.env["manpower_planning_teaching"]._fields["grade_class_ids"]
        from_str = """
        FROM (
            SELECT
                t.planning_id AS planning_id,
                term.id AS academic_term_id,
                t.id AS plan_teaching_id,
                t.subject_id AS subject_id,
                t.sub_subject_id AS sub_subject_id,
                t.grade_id AS grade_id,
                cls.%(col2)s AS grade_class_id,
                t.employee_id AS plan_employee_id,
                t.weekly_hours AS weekly_hours
            FROM manpower_planning_teaching t
            JOIN manpower_planning tp ON tp.id = t.planning_id
            JOIN school_academic_term term
                ON term.year_id = tp.academic_year_id
            JOIN %(rel)s cls ON cls.%(col1)s = t.id
            WHERE tp.school_id IS NOT NULL
                AND tp.academic_year_id IS NOT NULL
                AND t.load_basis = 'class'
        ) pl
        FULL OUTER JOIN (
            SELECT
                rp.id AS planning_id,
                h.academic_term_id AS academic_term_id,
                l.subject_id AS subject_id,
                l.sub_subject_id AS sub_subject_id,
                h.grade_id AS grade_id,
                h.grade_class_id AS grade_class_id,
                l.id AS line_id,
                te.employee_id AS employee_id,
                COALESCE(l.weekly_hours, 0) AS weekly_hours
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
            JOIN school_teacher te ON te.id = a.teacher_id
            WHERE rp.school_id IS NOT NULL
                AND rp.academic_year_id IS NOT NULL
        ) re
            ON re.planning_id = pl.planning_id
            AND re.academic_term_id = pl.academic_term_id
            AND re.subject_id = pl.subject_id
            AND COALESCE(re.sub_subject_id, 0)
                = COALESCE(pl.sub_subject_id, 0)
            AND re.grade_class_id = pl.grade_class_id
        JOIN manpower_planning p
            ON p.id = COALESCE(pl.planning_id, re.planning_id)
        """
        return from_str % {
            "rel": field.relation,
            "col1": field.column1,
            "col2": field.column2,
        }

    @api.model
    def _where(self):
        """Return the WHERE clause of the realization view.

        :return: SQL fragment keeping only the plannings that have a
            school and an academic year
        """
        where_str = """
        WHERE p.school_id IS NOT NULL
            AND p.academic_year_id IS NOT NULL
        """
        return where_str

    @api.model
    def _group_query(self):
        """Return the query of the subject class group rows.

        The plan side sums the Subject Class Group lines of a planning
        per term, subject, sub subject and grade. The realization side
        counts the groups of the term that have an active main assignment
        line, with the same active definition as the class rows. The
        members of the groups are not read, so a group of several classes
        is one row.

        :return: SQL SELECT string with the columns of the class query,
            in the same order
        :rtype: str
        """
        return """
        SELECT
            p.id AS planning_id,
            COALESCE(pl.academic_term_id, re.academic_term_id)
                AS academic_term_id,
            COALESCE(pl.subject_id, re.subject_id) AS subject_id,
            COALESCE(pl.grade_id, re.grade_id) AS grade_id,
            NULL::integer AS grade_class_id,
            pl.plan_teaching_id AS plan_teaching_id,
            CASE WHEN CARDINALITY(pl.employee_ids) = 1
                THEN pl.employee_ids[1]
            END AS plan_employee_id,
            re.line_id AS realization_line_id,
            CASE WHEN CARDINALITY(re.employee_ids) = 1
                THEN re.employee_ids[1]
            END AS realization_employee_id,
            COALESCE(pl.weekly_hours, 0) AS plan_weekly_hours,
            COALESCE(re.weekly_hours, 0) AS realization_weekly_hours,
            COALESCE(re.weekly_hours, 0) - COALESCE(pl.weekly_hours, 0)
                AS difference_weekly_hours,
            COALESCE(pl.group_count, 0)::integer AS plan_group_count,
            COALESCE(re.group_count, 0)::integer
                AS realization_group_count,
            EXISTS (
                SELECT 1
                FROM manpower_planning_teaching_assignment_line_rel rel
                WHERE rel.teaching_id = ANY(pl.teaching_ids)
                    AND rel.assignment_line_id = ANY(re.line_ids)
            ) AS is_generated,
            CASE
                WHEN pl.plan_teaching_id IS NOT NULL AND pl.is_vacant
                    THEN 'vacant'
                WHEN pl.plan_teaching_id IS NULL THEN 'unplanned'
                WHEN re.line_id IS NULL THEN 'not_realized'
                WHEN re.group_count != pl.group_count
                    THEN 'group_count_changed'
                WHEN re.employee_ids IS DISTINCT FROM pl.employee_ids
                    THEN 'teacher_changed'
                WHEN re.weekly_hours != pl.weekly_hours
                    OR re.min_weekly_hours != pl.min_weekly_hours
                    THEN 'hours_changed'
                ELSE 'match'
            END AS realization_state,
            p.company_id AS company_id,
            p.school_id AS school_id,
            p.academic_year_id AS academic_year_id,
            p.user_id AS user_id,
            p.state AS state,
            COALESCE(pl.sub_subject_id, re.sub_subject_id) AS sub_subject_id
        FROM (
            SELECT
                t.planning_id AS planning_id,
                term.id AS academic_term_id,
                t.subject_id AS subject_id,
                t.sub_subject_id AS sub_subject_id,
                t.grade_id AS grade_id,
                MIN(t.id) AS plan_teaching_id,
                ARRAY_AGG(t.id) AS teaching_ids,
                ARRAY_AGG(DISTINCT t.employee_id ORDER BY t.employee_id)
                    AS employee_ids,
                BOOL_OR(t.employee_id IS NULL) AS is_vacant,
                MAX(t.weekly_hours) AS weekly_hours,
                MIN(t.weekly_hours) AS min_weekly_hours,
                SUM(t.group_count) AS group_count
            FROM manpower_planning_teaching t
            JOIN manpower_planning tp ON tp.id = t.planning_id
            JOIN school_academic_term term
                ON term.year_id = tp.academic_year_id
            WHERE tp.school_id IS NOT NULL
                AND tp.academic_year_id IS NOT NULL
                AND t.load_basis = 'group'
                AND t.group_count > 0
            GROUP BY t.planning_id, term.id, t.subject_id, t.sub_subject_id,
                t.grade_id
        ) pl
        FULL OUTER JOIN (
            SELECT
                rp.id AS planning_id,
                g.academic_term_id AS academic_term_id,
                l.subject_id AS subject_id,
                l.sub_subject_id AS sub_subject_id,
                g.grade_id AS grade_id,
                MIN(l.id) AS line_id,
                ARRAY_AGG(l.id) AS line_ids,
                ARRAY_AGG(DISTINCT te.employee_id ORDER BY te.employee_id)
                    AS employee_ids,
                MAX(COALESCE(l.weekly_hours, 0)) AS weekly_hours,
                MIN(COALESCE(l.weekly_hours, 0)) AS min_weekly_hours,
                COUNT(DISTINCT g.id) AS group_count
            FROM manpower_planning rp
            JOIN school_academic_term rterm
                ON rterm.year_id = rp.academic_year_id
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
            GROUP BY rp.id, g.academic_term_id, l.subject_id,
                l.sub_subject_id, g.grade_id
        ) re
            ON re.planning_id = pl.planning_id
            AND re.academic_term_id = pl.academic_term_id
            AND re.subject_id = pl.subject_id
            AND COALESCE(re.sub_subject_id, 0)
                = COALESCE(pl.sub_subject_id, 0)
            AND re.grade_id = pl.grade_id
        JOIN manpower_planning p
            ON p.id = COALESCE(pl.planning_id, re.planning_id)
        WHERE p.school_id IS NOT NULL
            AND p.academic_year_id IS NOT NULL
        """
