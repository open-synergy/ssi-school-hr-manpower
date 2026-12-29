# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class ManpowerPlanningTeachingRealization(models.Model):
    # Compare the plan and the realization per sub subject. The plan and the
    # realization match on the subject and on the sub subject, an empty sub
    # subject matching an empty sub subject. The subject, teacher and
    # workload recaps sum per subject or employee, so they need no change.

    _name = "manpower_planning_teaching_realization"
    _inherit = "manpower_planning_teaching_realization"
    _depends = {
        "manpower_planning_teaching": ["sub_subject_id"],
        "school_teaching_assignment_line": ["sub_subject_id"],
    }

    sub_subject_id = fields.Many2one(
        string="Sub Subject",
        comodel_name="school_sub_subject",
        readonly=True,
        help="Part of the subject that is planned or actually taught.",
    )

    @property
    def _table_query(self):
        """Return the SQL query that backs this view model.

        The sub subject is part of the row order so that the ``id`` of the
        rows of one subject and class stays stable.

        :return: SQL string of the parent, one row per sub subject
        :rtype: str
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
        """Add the sub subject as the last column of the SELECT clause.

        :return: SQL fragment of the parent with the sub subject
        :rtype: str
        """
        return (
            super()._select()
            + """,
            COALESCE(pl.sub_subject_id, re.sub_subject_id) AS sub_subject_id
        """
        )

    @api.model
    def _from(self):
        """Return the FROM clause joined on the sub subject too.

        Override of the parent without ``super()``: both sides select the
        sub subject and the join compares it, with 0 standing for empty.

        :return: SQL fragment joining the plan and the realization
        :rtype: str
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
    def _group_query(self):
        """Return the group rows summed and matched per sub subject.

        Override of the parent without ``super()``, the same query with the
        sub subject in the columns, the grouping and the join.

        :return: SQL SELECT string with the columns of the class query, in
            the same order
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
