# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from collections import OrderedDict

from odoo import _, models
from odoo.exceptions import UserError
from odoo.tools import float_round


# Adds the import of the extracurricular coaches to the school manpower
# planning. The coaches come from the instructors of the extracurricular
# offerings of the school and the academic year, and the weekly hours
# from the scheduled sessions of those offerings in the planning period.
class ManpowerPlanning(models.Model):
    _name = "manpower_planning"
    _inherit = ["manpower_planning"]

    def action_import_extracurricular(self):
        """Add assignment lines for the extracurricular coaches.

        Triggered by the **Import Extracurricular Coaches** button of a
        draft planning that has a school. One line is created per
        extracurricular, teacher employee and role of the offerings of
        the academic year of the planning, so an extracurricular that
        runs in each term gets one line, not two. Importing again adds
        no duplicate line.

        :return: nothing; the new lines appear on the Additional
            Assignments tab
        """
        for record in self.sudo():
            record._import_extracurricular()

    def _import_extracurricular(self):
        """Create or complete the extracurricular coach lines.

        The open and done offerings of the school and of the academic
        year are read. Each instructor that is a school teacher and that
        no line of the planning links yet is grouped by extracurricular,
        teacher employee and role. An offering without any instructor
        gives a vacant group of its extracurricular. A group whose key
        already belongs to an imported extracurricular line is added to
        that line and the hours of the line are calculated again from
        all of its links; any other group gets a new line locked on the
        employee and the hours. External instructors are never imported.

        :raises UserError: when the planning is not a draft with a
            school, an academic year and a period, or the school has no
            extracurricular assignment type
        """
        self.ensure_one()
        if not self._check_import_extracurricular_condition():
            error_message = _(
                """
Context: Import extracurricular coaches
Database ID: %s
Problem: Manpower planning is not in draft, has no school, academic
year or period, or the school has no extracurricular assignment type
Solution: Select a school, an academic year and a period on a draft
manpower planning, and set the MPP Extracurricular Type on the school
before the import
"""
            )
            raise UserError(error_message % (self.id,))
        offerings = self.env["school_extracurricular_offering"].search(
            self._get_extracurricular_offering_criteria(), order="id"
        )
        existing = {}
        for line in self.assignment_ids.filtered(self._is_extracurricular_line):
            existing.setdefault(self._get_extracurricular_line_key(line), line)
        groups = self._get_extracurricular_groups(offerings)
        assignment_model = self.env["manpower_planning_assignment"]
        for key, group in groups.items():
            line = existing.get(key)
            if line:
                self._update_extracurricular_assignment(line, group)
                continue
            assignment_model.create(
                self._prepare_extracurricular_assignment_data(key, group)
            )

    def _check_import_extracurricular_condition(self):
        """Tell whether the planning can import the extracurricular.

        :return: True when the planning is in draft, has a school, an
            academic year and a period that does not end before it
            starts, and the school has an extracurricular assignment
            type; never raises
        """
        self.ensure_one()
        return bool(
            self.state == "draft"
            and self.school_id
            and self.academic_year_id
            and self.date_start
            and self.date_end
            and self.date_end >= self.date_start
            and self.school_id.manpower_extracurricular_type_id
        )

    def _get_extracurricular_offering_criteria(self):
        """Build the domain of the offerings to import.

        Extension point: override to narrow or widen the source.

        :return: search domain of the open and done offerings of the
            school and of the academic year of the planning
        """
        self.ensure_one()
        return [
            ("school_id", "=", self.school_id.id),
            ("academic_year_id", "=", self.academic_year_id.id),
            ("state", "in", ["open", "done"]),
        ]

    def _get_extracurricular_groups(self, offerings):
        """Group the offerings of the import by the key of a line.

        The instructors and the offerings already linked to a line of
        the planning are left out. An offering that has no instructor
        at all makes a vacant group; an offering that only has external
        instructors makes none.

        :param offerings: the ``school_extracurricular_offering``
            records read for the planning
        :return: ordered dict of the group key to a dict with the
            ``instructors`` and the ``offerings`` of the group
        """
        self.ensure_one()
        linked_instructors = self.assignment_ids.mapped(
            "extracurricular_instructor_ids"
        )
        linked_offerings = self.assignment_ids.mapped("extracurricular_offering_ids")
        groups = OrderedDict()
        for offering in offerings:
            if not offering.instructor_ids:
                if offering in linked_offerings:
                    continue
                key = self._get_extracurricular_offering_key(offering)
                group = groups.setdefault(key, self._get_empty_extracurricular_group())
                group["offerings"] |= offering
                continue
            for instructor in offering.instructor_ids.filtered("teacher_id"):
                if instructor in linked_instructors:
                    continue
                key = self._get_extracurricular_group_key(instructor)
                group = groups.setdefault(key, self._get_empty_extracurricular_group())
                group["instructors"] |= instructor
        return groups

    def _get_empty_extracurricular_group(self):
        """Build an empty group of the import.

        :return: dict with an empty ``instructors`` recordset and an
            empty ``offerings`` recordset
        """
        return {
            "instructors": self.env["school_extracurricular_offering_instructor"],
            "offerings": self.env["school_extracurricular_offering"],
        }

    def _get_extracurricular_group_key(self, instructor):
        """Build the key that decides which instructors share a line.

        Extension point: override to group the instructors differently.

        :param instructor: a ``school_extracurricular_offering_instructor``
            record whose teacher is set
        :return: tuple of the extracurricular id, the teacher employee
            id and the role; the employee id is False when the teacher
            has no employee
        """
        return (
            instructor.offering_id.extracurricular_id.id,
            instructor.teacher_id.employee_id.id,
            instructor.role,
        )

    def _get_extracurricular_offering_key(self, offering):
        """Build the key of the vacant line of an offering.

        :param offering: a ``school_extracurricular_offering`` record
            without instructor
        :return: tuple of the extracurricular id, False for the
            employee and False for the role
        """
        return (offering.extracurricular_id.id, False, False)

    def _is_extracurricular_line(self, line):
        """Tell whether an assignment line is an imported coach line.

        :param line: a ``manpower_planning_assignment`` record
        :return: True when the line was imported and links instructors
            or offerings of the extracurricular
        """
        return bool(
            line.is_imported
            and (
                line.extracurricular_instructor_ids or line.extracurricular_offering_ids
            )
        )

    def _get_extracurricular_line_key(self, line):
        """Build the group key of an existing imported coach line.

        It is the same key as the group key of the import, built from
        the first link and the employee of the line.

        :param line: an imported ``manpower_planning_assignment`` record
        :return: tuple of the extracurricular id, the employee id of
            the line and the role; the role is False for a vacant line
            of an offering without instructor
        """
        if line.extracurricular_instructor_ids:
            instructor = line.extracurricular_instructor_ids[0]
            return (
                instructor.offering_id.extracurricular_id.id,
                line.employee_id.id,
                instructor.role,
            )
        return (
            line.extracurricular_offering_ids[0].extracurricular_id.id,
            line.employee_id.id,
            False,
        )

    def _get_extracurricular_line_offerings(self, instructors, offerings):
        """Collect the offerings a line is made of.

        :param instructors: the instructors linked to the line
        :param offerings: the offerings without instructor linked to
            the line
        :return: the offerings of the instructors and the offerings
            given
        """
        return instructors.mapped("offering_id") | offerings

    def _compute_extracurricular_weekly_hours(self, offerings):
        """Calculate the weekly hours of the sessions of the offerings.

        Extension point: override to count the sessions differently.
        The hours of every counted session, that is its end time minus
        its start time, are added and divided by the number of weeks of
        the planning period, that is its number of days divided by 7.
        The result is rounded to the nearest whole hour.

        :param offerings: the ``school_extracurricular_offering``
            records of one line
        :return: the weekly hours as an integer
        """
        self.ensure_one()
        total = 0.0
        for offering in offerings:
            for session in offering.session_ids:
                if self._check_extracurricular_session_condition(session):
                    total += session.time_end - session.time_start
        weeks = ((self.date_end - self.date_start).days + 1) / 7.0
        return int(float_round(total / weeks, precision_digits=0))

    def _check_extracurricular_session_condition(self, session):
        """Tell whether a session counts for the weekly hours.

        Extension point: override to count more or fewer sessions.

        :param session: a ``school_extracurricular_session`` record
        :return: True when the session is not cancelled and its date is
            within the period of the planning; never raises
        """
        self.ensure_one()
        return bool(
            session.state != "cancelled"
            and self.date_start <= session.date <= self.date_end
        )

    def _compute_extracurricular_class_count(self, offerings):
        """Count the classes of the offerings of one line.

        :param offerings: the ``school_extracurricular_offering``
            records of one line
        :return: the largest number of active groups of one offering,
            where an offering without an active group counts as one
            class; 0 when there is no offering
        """
        self.ensure_one()
        result = 0
        for offering in offerings:
            group_count = len(offering.group_ids.filtered("active"))
            result = max(result, group_count, 1)
        return result

    def _update_extracurricular_assignment(self, line, group):
        """Add the links of a group to an existing coach line.

        The hours and the number of classes of the line are calculated
        again from all of its links. The correction hours are kept.

        :param line: the imported ``manpower_planning_assignment``
        :param group: the dict of the ``instructors`` and the
            ``offerings`` to add
        """
        self.ensure_one()
        line.write(
            {
                "extracurricular_instructor_ids": [
                    (4, x.id) for x in group["instructors"]
                ],
                "extracurricular_offering_ids": [(4, x.id) for x in group["offerings"]],
            }
        )
        offerings = self._get_extracurricular_line_offerings(
            line.extracurricular_instructor_ids,
            line.extracurricular_offering_ids,
        )
        line.write(
            {
                "hours": self._compute_extracurricular_weekly_hours(offerings),
                "class_count": self._compute_extracurricular_class_count(offerings),
            }
        )

    def _prepare_extracurricular_assignment_data(self, key, group):
        """Build the values of the assignment line of a group.

        Extension point: override to carry extra fields into the line.

        :param key: the group key; its second item is the employee id
            and its third item is the role
        :param group: the dict of the ``instructors`` and the
            ``offerings`` of the group
        :return: dict of ``manpower_planning_assignment`` values; the
            hours are the weekly hours of the sessions
        """
        self.ensure_one()
        offerings = self._get_extracurricular_line_offerings(
            group["instructors"], group["offerings"]
        )
        position = "coach"
        if key[2] == "assistant":
            position = "assistant"
        return {
            "planning_id": self.id,
            "type_id": self.school_id.manpower_extracurricular_type_id.id,
            "employee_id": key[1],
            "position": position,
            "hours": self._compute_extracurricular_weekly_hours(offerings),
            "class_count": self._compute_extracurricular_class_count(offerings),
            "is_imported": True,
            "extracurricular_instructor_ids": [(6, 0, group["instructors"].ids)],
            "extracurricular_offering_ids": [(6, 0, group["offerings"].ids)],
        }
