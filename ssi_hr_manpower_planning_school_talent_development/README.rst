.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

====================================================
HR - Manpower Planning - School - Talent Development
====================================================

Glue between the school manpower planning (MPP) of ``ssi_hr_manpower_planning_school``
and the achievement coaching of ``ssi_school_talent_development``. A draft school
planning gets the **Import Talent Development Coaches** button, which adds one
additional assignment line for each talent program and teacher employee of the open
talent developments of the school and the academic year of the planning. The type of the
line is the academic or non-academic coaching type of the school, following the talent
type of the program, and the weekly hours are calculated from the training sessions of
the talent developments in the period of the planning. A talent development without any
coach adds a vacant coach line. Coaches that are external persons are not imported.
Importing again adds only what is new, and a line keeps the coaches and talent
developments it came from.

This module is installed automatically when both modules it connects are installed.


Work Instruction
================

* `Import Talent Development Coaches <docs/manpower_planning/index.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-school-hr-manpower
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *HR - Manpower Planning - School - Talent Development*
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
