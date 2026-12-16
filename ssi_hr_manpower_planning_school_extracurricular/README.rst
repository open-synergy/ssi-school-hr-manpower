.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

=================================================
HR - Manpower Planning - School - Extracurricular
=================================================

Glue between the school manpower planning (MPP) of ``ssi_hr_manpower_planning_school``
and the extracurricular sessions of ``ssi_school_extracurricular_session``. A draft
school planning gets the **Import Extracurricular Coaches** button, which adds one
additional assignment line for each extracurricular, teacher employee and role of the
open and done extracurricular offerings of the school and the academic year of the
planning. The role of the instructor gives the position (coach or assistant coach), the
weekly hours are calculated from the scheduled sessions of the offerings in the period
of the planning, and the number of classes is the largest number of groups of one of the
offerings. An offering without any instructor adds a vacant coach line. Instructors that
are external contacts are not imported. Importing again adds only what is new, and a line
keeps the instructors and offerings it came from.

This module is installed automatically when both modules it connects are installed.


Work Instruction
================

* `Import Extracurricular Coaches <docs/manpower_planning/index.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-school-hr-manpower
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *HR - Manpower Planning - School - Extracurricular*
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
