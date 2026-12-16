# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from collections import OrderedDict

from odoo import _, models
from odoo.exceptions import UserError
from odoo.tools import float_round


# Adds the import of the achievement coaches to the school manpower
# planning. The coaches come from the open talent developments of the
# school and the academic year, and the weekly hours from the training
# sessions of those talent developments in the planning period.
class ManpowerPlanning(models.Model):
    _name = "manpower_planning"
    _inherit = ["manpower_planning"]

    def action_import_talent_development(self):
        """Add assignment lines for the achievement coaches.

        Triggered by the **Import Talent Development Coaches** button of
        a draft planning that has a school. One line is created per
        talent program and teacher employee of the open talent
        developments of the academic year of the planning, so a program
        that runs in each term gets one line, not two. Importing again
        adds no duplicate line.

        :return: nothing; the new lines appear on the Additional
            Assignments tab
        """
        for record in self.sudo():
            record._import_talent_development()

    def _import_talent_development(self):
        """Create or complete the achievement coach lines.

        The open talent developments of the school and of the academic
        year are read. Each coach that is a school teacher and that no
        line of the planning links yet is grouped by program and teacher
        employee. A talent development without any coach gives a vacant
        group of its program. A group whose key already belongs to an
        imported talent development line is added to that line and the
        hours of the line are calculated again from all of its links;
        any other group gets a new line locked on the employee and the
        hours. External coaches are never imported.

        :raises UserError: when the planning is not a draft with a
            school, an academic year and a period, or the school has no
            assignment type for a talent type of the talent developments
        """
        self.ensure_one()
        if not self._check_import_talent_development_condition():
            error_message = _(
                """
Context: Import talent development coaches
Database ID: %s
Problem: Manpower planning is not in draft, or has no school, academic
year or period
Solution: Select a school, an academic year and a period on a draft
manpower planning before the import
"""
            )
            raise UserError(error_message % (self.id,))
        developments = self.env["school_talent_development"].search(
            self._get_talent_development_criteria(), order="id"
        )
        self._check_talent_development_types(developments)
        existing = {}
        for line in self.assignment_ids.filtered(self._is_talent_development_line):
            existing.setdefault(self._get_talent_development_line_key(line), line)
        groups = self._get_talent_development_groups(developments)
        assignment_model = self.env["manpower_planning_assignment"]
        for key, group in groups.items():
            line = existing.get(key)
            if line:
                self._update_talent_development_assignment(line, group)
                continue
            assignment_model.create(
                self._prepare_talent_development_assignment_data(key, group)
            )

    def _check_import_talent_development_condition(self):
        """Tell whether the planning can import the talent development.

        :return: True when the planning is in draft and has a school, an
            academic year and a period that does not end before it
            starts; never raises
        """
        self.ensure_one()
        return bool(
            self.state == "draft"
            and self.school_id
            and self.academic_year_id
            and self.date_start
            and self.date_end
            and self.date_end >= self.date_start
        )

    def _get_talent_development_type_field(self):
        """Name the school field of the assignment type of each talent type.

        Extension point: override to map a talent type differently.

        :return: dict of the talent type of a program to the name of the
            Many2one field of the school that holds its assignment type
        """
        return {
            "academic": "manpower_binpres_academic_type_id",
            "non_academic": "manpower_binpres_non_academic_type_id",
        }

    def _get_talent_development_type(self, talent_type):
        """Find the assignment type of a talent type.

        :param talent_type: ``academic`` or ``non_academic``
        :return: the ``manpower_planning_assignment_type`` of the school
            of the planning, empty when the school has none
        """
        self.ensure_one()
        field_name = self._get_talent_development_type_field()[talent_type]
        return self.school_id[field_name]

    def _check_talent_development_types(self, developments):
        """Check that the school has a type for each talent type.

        :param developments: the ``school_talent_development`` records
            read for the planning
        :raises UserError: when a talent type of the talent developments
            has no assignment type on the school; the message names the
            school setting that is empty
        """
        self.ensure_one()
        type_field = self._get_talent_development_type_field()
        for talent_type in sorted(set(developments.mapped("talent_type"))):
            if self._get_talent_development_type(talent_type):
                continue
            field = self.school_id._fields[type_field[talent_type]]
            error_message = _(
                """
Context: Import talent development coaches
Database ID: %(id)s
Problem: The school has no assignment type for the talent type %(talent)s
Solution: Set the %(setting)s on the school before the import
"""
            )
            raise UserError(
                error_message
                % {
                    "id": self.id,
                    "talent": talent_type,
                    "setting": field.string,
                }
            )

    def _get_talent_development_criteria(self):
        """Build the domain of the talent developments to import.

        Extension point: override to narrow or widen the source.

        :return: search domain of the open talent developments of the
            school and of the academic year of the planning
        """
        self.ensure_one()
        return [
            ("school_id", "=", self.school_id.id),
            ("academic_year_id", "=", self.academic_year_id.id),
            ("state", "=", "open"),
        ]

    def _get_talent_development_groups(self, developments):
        """Group the talent developments of the import by line key.

        The coaches and the talent developments already linked to a
        line of the planning are left out. A talent development that
        has no coach at all makes a vacant group; one that only has
        external coaches makes none.

        :param developments: the ``school_talent_development`` records
            read for the planning
        :return: ordered dict of the group key to a dict with the
            ``coaches`` and the ``developments`` of the group
        """
        self.ensure_one()
        linked_coaches = self.assignment_ids.mapped("talent_development_coach_ids")
        linked_developments = self.assignment_ids.mapped("talent_development_ids")
        groups = OrderedDict()
        for development in developments:
            if not development.coach_ids:
                if development in linked_developments:
                    continue
                key = self._get_talent_development_vacant_key(development)
                group = groups.setdefault(key, self._get_empty_talent_group())
                group["developments"] |= development
                continue
            for coach in development.coach_ids.filtered("teacher_id"):
                if coach in linked_coaches:
                    continue
                key = self._get_talent_development_group_key(coach)
                group = groups.setdefault(key, self._get_empty_talent_group())
                group["coaches"] |= coach
        return groups

    def _get_empty_talent_group(self):
        """Build an empty group of the import.

        :return: dict with an empty ``coaches`` recordset and an empty
            ``developments`` recordset
        """
        return {
            "coaches": self.env["school_talent_development_coach"],
            "developments": self.env["school_talent_development"],
        }

    def _get_talent_development_group_key(self, coach):
        """Build the key that decides which coaches share a line.

        Extension point: override to group the coaches differently.

        :param coach: a ``school_talent_development_coach`` record whose
            teacher is set
        :return: tuple of the program id and the teacher employee id;
            the employee id is False when the teacher has no employee
        """
        return (
            coach.development_id.program_id.id,
            coach.teacher_id.employee_id.id,
        )

    def _get_talent_development_vacant_key(self, development):
        """Build the key of the vacant line of a talent development.

        :param development: a ``school_talent_development`` record
            without coach
        :return: tuple of the program id and False for the employee
        """
        return (development.program_id.id, False)

    def _is_talent_development_line(self, line):
        """Tell whether an assignment line is an imported coach line.

        :param line: a ``manpower_planning_assignment`` record
        :return: True when the line was imported and links coaches or
            talent developments
        """
        return bool(
            line.is_imported
            and (line.talent_development_coach_ids or line.talent_development_ids)
        )

    def _get_talent_development_line_key(self, line):
        """Build the group key of an existing imported coach line.

        It is the same key as the group key of the import, built from
        the first link and the employee of the line.

        :param line: an imported ``manpower_planning_assignment`` record
        :return: tuple of the program id and the employee id of the line
        """
        if line.talent_development_coach_ids:
            program = line.talent_development_coach_ids[0].development_id.program_id
        else:
            program = line.talent_development_ids[0].program_id
        return (program.id, line.employee_id.id)

    def _get_talent_development_line_developments(self, coaches, developments):
        """Collect the talent developments a line is made of.

        :param coaches: the coaches linked to the line
        :param developments: the talent developments without coach
            linked to the line
        :return: the talent developments of the coaches and the talent
            developments given
        """
        return coaches.mapped("development_id") | developments

    def _compute_talent_development_weekly_hours(self, developments):
        """Calculate the weekly hours of the sessions of the developments.

        Extension point: override to count the sessions differently.
        The hours of every counted session, that is its end time minus
        its start time, are added and divided by the number of weeks of
        the planning period, that is its number of days divided by 7.
        The result is rounded to the nearest whole hour.

        :param developments: the ``school_talent_development`` records
            of one line
        :return: the weekly hours as an integer
        """
        self.ensure_one()
        total = 0.0
        for development in developments:
            for session in development.session_ids:
                if self._check_talent_development_session_condition(session):
                    total += session.time_end - session.time_start
        weeks = ((self.date_end - self.date_start).days + 1) / 7.0
        return int(float_round(total / weeks, precision_digits=0))

    def _check_talent_development_session_condition(self, session):
        """Tell whether a session counts for the weekly hours.

        Extension point: override to count more or fewer sessions.

        :param session: a ``school_talent_development_session`` record
        :return: True when its date is within the period of the
            planning, it has an end time after its start time and it
            is not cancelled; never raises
        """
        self.ensure_one()
        return bool(
            session.state != "cancel"
            and self.date_start <= session.date <= self.date_end
            and session.time_end > session.time_start
        )

    def _update_talent_development_assignment(self, line, group):
        """Add the links of a group to an existing coach line.

        The hours of the line are calculated again from all of its
        links. The correction hours are kept.

        :param line: the imported ``manpower_planning_assignment``
        :param group: the dict of the ``coaches`` and the
            ``developments`` to add
        """
        self.ensure_one()
        line.write(
            {
                "talent_development_coach_ids": [(4, x.id) for x in group["coaches"]],
                "talent_development_ids": [(4, x.id) for x in group["developments"]],
            }
        )
        developments = self._get_talent_development_line_developments(
            line.talent_development_coach_ids, line.talent_development_ids
        )
        line.write(
            {"hours": self._compute_talent_development_weekly_hours(developments)}
        )

    def _prepare_talent_development_assignment_data(self, key, group):
        """Build the values of the assignment line of a group.

        Extension point: override to carry extra fields into the line.

        :param key: the group key; its second item is the employee id
        :param group: the dict of the ``coaches`` and the
            ``developments`` of the group
        :return: dict of ``manpower_planning_assignment`` values; the
            type follows the talent type of the program and the hours
            are the weekly hours of the sessions
        """
        self.ensure_one()
        developments = self._get_talent_development_line_developments(
            group["coaches"], group["developments"]
        )
        assignment_type = self._get_talent_development_type(developments[0].talent_type)
        return {
            "planning_id": self.id,
            "type_id": assignment_type.id,
            "employee_id": key[1],
            "position": "coach",
            "hours": self._compute_talent_development_weekly_hours(developments),
            "class_count": 1,
            "is_imported": True,
            "talent_development_coach_ids": [(6, 0, group["coaches"].ids)],
            "talent_development_ids": [(6, 0, group["developments"].ids)],
        }
