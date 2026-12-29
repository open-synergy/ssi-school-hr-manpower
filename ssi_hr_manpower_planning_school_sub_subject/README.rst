.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

==============================================
HR - Manpower Planning - School - Sub Subject
==============================================

Glue between the school manpower planning (MPP) of ``ssi_hr_manpower_planning_school``
and the sub subjects of ``ssi_school_academic_sub_subject``. A curriculum line with sub
subjects generates one teaching line per sub subject, with the manpower weekly hours of
the line split over the sub subjects by their weekly hours. Each teaching line has its
own main teacher, the teaching assignments generated from it carry the sub subject, the
surplus of subject class groups is reported per sub subject, and the teaching
realization is compared per sub subject. Without sub subjects the figures are the same
as without this module.

This module is installed automatically when both modules it connects are installed.


Work Instruction
================

* `Generate Sub Subject Teaching and Teaching Assignments <docs/manpower_planning/index.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-school-hr-manpower
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *HR - Manpower Planning - School - Sub Subject*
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
