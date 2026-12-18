# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import _, models
from odoo.exceptions import UserError


# Adds the import of the picket duties to the school manpower planning.
# The picket lines come from the lines of the duty rosters of the school
# and of the academic year, and the weekly hours from the duty days per
# week and the daily hours of those lines.
class ManpowerPlanning(models.Model):
    _name = "manpower_planning"
    _inherit = ["manpower_planning"]

    def copy_data(self, default=None):
        """Copy the planning without the picket lines of the duty roster.

        A picket line imported from the duty roster is not copied: the
        link to the duty roster line is not copied, and a picket line
        without the link is rejected. The other additional assignment
        lines are copied as usual. The copy imports the duty roster
        again with the **Import Duty Roster** button. A value given for
        ``assignment_ids`` in ``default`` is used as it is.

        :param default: values that override the copied values
        :return: list with a dict of the values of the copy
        """
        self.ensure_one()
        default = dict(default or {})
        if "assignment_ids" not in default:
            lines = self.assignment_ids.sorted("id").filtered(
                lambda line: not self._is_duty_roster_line(line)
            )
            default["assignment_ids"] = [
                (0, 0, vals) for vals in (line.copy_data()[0] for line in lines) if vals
            ]
        return super().copy_data(default=default)

    def _is_duty_roster_line(self, line):
        """Tell whether an assignment line is a picket line of the roster.

        :param line: a ``manpower_planning_assignment`` record
        :return: True when the line is linked to a duty roster line or
            is of the picket category
        """
        return bool(line.duty_roster_line_id or line.category == "picket")

    def action_import_duty_roster(self):
        """Add assignment lines for the picket duties of the duty roster.

        Triggered by the **Import Duty Roster** button of a draft
        planning that has a school. One locked picket line is created
        for each duty roster line of the school and of the academic year
        of the planning that no line of the planning is linked to yet,
        so importing again adds no duplicate line.

        :return: nothing; the new lines appear on the Additional
            Assignments tab
        """
        for record in self.sudo():
            record._import_duty_roster()

    def _import_duty_roster(self):
        """Create the picket lines of the duty roster lines.

        The duty roster lines of the school and of the academic year,
        in a roster that is not cancelled, are read. A line that a line
        of the planning is already linked to is left out; every other
        line gets a new picket line locked on the employee and the hours.

        :raises UserError: when the planning is not a draft with a
            school and an academic year, or the school has no picket
            assignment type
        """
        self.ensure_one()
        if not self._check_import_duty_roster_condition():
            error_message = _(
                """
Context: Import duty roster
Database ID: %s
Problem: Manpower planning is not in draft, has no school or academic
year, or the school has no picket assignment type
Solution: Select a school and an academic year on a draft manpower
planning, and set the MPP Picket Type on the school before the import
"""
            )
            raise UserError(error_message % (self.id,))
        roster_lines = self.env["school_duty_roster_line"].search(
            self._get_duty_roster_line_criteria(), order="id"
        )
        linked = self.assignment_ids.mapped("duty_roster_line_id")
        assignment_model = self.env["manpower_planning_assignment"]
        for roster_line in roster_lines - linked:
            assignment_model.create(
                self._prepare_duty_roster_assignment_data(roster_line)
            )

    def _check_import_duty_roster_condition(self):
        """Tell whether the planning can import the duty roster.

        :return: True when the planning is in draft, has a school and an
            academic year, and the school has a picket assignment type;
            never raises
        """
        self.ensure_one()
        return bool(
            self.state == "draft"
            and self.school_id
            and self.academic_year_id
            and self.school_id.manpower_picket_type_id
        )

    def _get_duty_roster_line_criteria(self):
        """Build the domain of the duty roster lines to import.

        Extension point: override to narrow or widen the source.

        :return: search domain of the lines of the duty rosters of the
            school and of the academic year of the planning that are
            not cancelled
        """
        self.ensure_one()
        return [
            ("roster_id.school_id", "=", self.school_id.id),
            ("roster_id.academic_year_id", "=", self.academic_year_id.id),
            ("roster_id.state", "!=", "cancel"),
        ]

    def _prepare_duty_roster_assignment_data(self, roster_line):
        """Build the values of the picket line of a duty roster line.

        Extension point: override to carry extra fields into the line.

        :param roster_line: a ``school_duty_roster_line`` record
        :return: dict of ``manpower_planning_assignment`` values; the
            hours are the duty days per week times the daily hours, the
            employee is empty for a vacant roster line and the notes are
            the name of the duty position
        """
        self.ensure_one()
        employee_id = False
        if not roster_line.is_vacant:
            employee_id = roster_line.employee_id.id
        return {
            "planning_id": self.id,
            "type_id": self.school_id.manpower_picket_type_id.id,
            "employee_id": employee_id,
            "hours": roster_line.weekly_duty_days * roster_line.daily_hours,
            "notes": roster_line.position_id.name,
            "date_start": roster_line.date_start,
            "date_end": roster_line.date_end,
            "is_imported": True,
            "duty_roster_line_id": roster_line.id,
        }
