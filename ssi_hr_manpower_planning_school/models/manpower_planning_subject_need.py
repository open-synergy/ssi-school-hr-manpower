# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class ManpowerPlanningSubjectNeed(models.Model):
    """
    Read-only SQL view that recaps the teacher need of every subject in
    every school manpower planning: the total final weekly hours of the
    teaching lines of the subject, the teacher mandatory weekly hours of
    the school, and the number of teachers the subject needs, which is
    the total hours divided by the mandatory hours. A subject without a
    teaching line has no row. When the school has no mandatory weekly
    hours the teacher need is zero. It feeds the teacher need tab of the
    planning form and the teacher need analysis.
    """

    _name = "manpower_planning_subject_need"
    _description = "Manpower Planning Subject Need"
    _auto = False
    _order = "planning_id, subject_id"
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
        "school": [
            "teacher_mandatory_weekly_hours",
        ],
    }

    planning_id = fields.Many2one(
        string="# Manpower Planning",
        comodel_name="manpower_planning",
        readonly=True,
        help="Manpower planning document the teacher need belongs to.",
    )
    subject_id = fields.Many2one(
        string="Subject",
        comodel_name="school_subject",
        readonly=True,
        help="Subject the teacher need is recapped for.",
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
    total_weekly_hours = fields.Integer(
        string="Total Weekly Hours",
        readonly=True,
        help="Sum of the final weekly hours of the teaching lines of the "
        "subject in the planning.",
    )
    mandatory_weekly_hours = fields.Integer(
        string="Mandatory Weekly Hours",
        readonly=True,
        help="Teacher mandatory weekly hours of the school of the "
        "planning. It is zero when the school has not set it.",
    )
    teacher_need = fields.Float(
        string="Teacher Need",
        digits=(16, 2),
        readonly=True,
        help="Total weekly hours divided by the mandatory weekly hours. "
        "It is zero when the school has no mandatory weekly hours.",
    )

    @property
    def _table_query(self):
        """Return the SQL query that backs this view model.

        :return: SQL string selecting one row per planning and subject
        """
        return "%s %s %s" % (
            self._select(),
            self._from(),
            self._group_by(),
        )

    @api.model
    def _select(self):
        """Return the SELECT clause of the subject need view.

        :return: SQL fragment selecting the hours summed per subject
        """
        select_str = """
        SELECT
            ROW_NUMBER() OVER (
                ORDER BY t.planning_id, t.subject_id
            ) AS id,
            t.planning_id AS planning_id,
            t.subject_id AS subject_id,
            p.company_id AS company_id,
            p.school_id AS school_id,
            p.academic_year_id AS academic_year_id,
            p.user_id AS user_id,
            p.state AS state,
            SUM(COALESCE(t.final_weekly_hours, 0)) AS total_weekly_hours,
            COALESCE(s.teacher_mandatory_weekly_hours, 0)
                AS mandatory_weekly_hours,
            CASE WHEN COALESCE(s.teacher_mandatory_weekly_hours, 0) > 0
                THEN SUM(COALESCE(t.final_weekly_hours, 0))::float
                    / s.teacher_mandatory_weekly_hours
                ELSE 0::float
            END AS teacher_need
        """
        return select_str

    @api.model
    def _from(self):
        """Return the FROM clause of the subject need view.

        :return: SQL fragment joining the teaching lines to their
            planning and school
        """
        from_str = """
        FROM manpower_planning_teaching t
        JOIN manpower_planning p ON p.id = t.planning_id
        LEFT JOIN school s ON s.id = p.school_id
        """
        return from_str

    @api.model
    def _group_by(self):
        """Return the GROUP BY clause of the subject need view.

        :return: SQL fragment grouping per planning and subject
        """
        group_by_str = """
        GROUP BY
            t.planning_id,
            t.subject_id,
            p.company_id,
            p.school_id,
            p.academic_year_id,
            p.user_id,
            p.state,
            s.teacher_mandatory_weekly_hours
        """
        return group_by_str
