.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

=============================================
HR - Manpower Planning - School - Duty Roster
=============================================

Glue between the school manpower planning (MPP) of ``ssi_hr_manpower_planning_school``
and the school duty roster of ``ssi_school_duty_roster``. A draft school planning gets
the **Import Duty Roster** button, which adds one picket line to the additional
assignments for each line of the duty rosters of the school and the academic year of the
planning that are not cancelled. The weekly hours are the duty days per week times the
daily hours of the duty roster line, a vacant duty roster line gives a vacant picket
line, and the line keeps the duty roster line it came from. Importing again adds only
the duty roster lines that are not linked yet.

The picket lines are locked on the assignment type, the employee and the hours, so they
stay in line with the duty roster; a correction is entered in the correction hours. A
picket line cannot be made by hand: it needs a duty roster line, and the picket types are
not offered when a line is added in the planning.

Duplicating a planning does not copy its picket lines: they are imported from the duty
roster, so the copy starts without them. Press **Import Duty Roster** on the copy to
add the picket lines again. The other additional assignment lines are copied as usual.

This module is installed automatically when both modules it connects are installed.


Work Instruction
================

* `Import Duty Roster <docs/manpower_planning/index.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-school-hr-manpower
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *HR - Manpower Planning - School - Duty Roster*
6.  Install the module


Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/open-synergy/ssi-school-hr-manpower/issues>`_. In case of trouble, please
check there if your issue has already been reported. If you spotted it first,
help us smash it by providing detailed and welcomed feedback.


Credits
=======

Contributors
------------

* Andhitia Rama <andhitia.r@gmail.com>

Maintainer
----------

.. image:: https://simetri-sinergi.id/logo.png
   :alt: PT. Simetri Sinergi Indonesia
   :target: https://simetri-sinergi.id

This module is maintained by the PT. Simetri Sinergi Indonesia.
