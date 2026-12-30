.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

===============================
HR - Manpower Planning - School
===============================

Extends the manpower planning (MPP) of ``ssi_hr_manpower_planning`` for schools. A
planning gets the school unit, academic year and school curriculums (one per grade), a teaching assignment plan
per subject, grade and class with the weekly lesson hours, the teacher and the co-teacher,
and the additional assignments (structural, additional duty, non-teacher, picket,
achievement coaching and extracurricular coach) with their hours. A workload analysis
recaps the teaching and assignment hours per employee. A teacher need analysis recaps, per subject, the total final weekly hours of the teaching lines divided by the teacher mandatory weekly hours of the school (zero when the school has not set them). The teaching lines can be
generated from the open school curriculums of the school; the weekly hours are the yearly hours over all the effective weeks of the grade, and a curriculum line of 0 hours (JP)
does not produce a teaching line. The school stores the MPP settings: the teacher job
position, which the teaching lines of its plannings carry so the teaching rows of the summary
have a job position, and the assignment type of the homeroom teacher and of each import source (picket,
extracurricular, academic and non-academic achievement coaching). Every teaching and assignment line has a correction and a final figure: the calculated hours stay as
calculated, the correction (which can be negative) adjusts them, and only the final hours feed the
workload and the printed report. Lines generated from the curriculum or imported from the source
modules are locked on the figures of the source. A smart button on the planning opens the teaching realization: for every term of the academic year, subject and class it compares the plan with the school teaching assignments and shows the planned and the actual teacher and hours with a status (Vacant Plan, Unplanned, Not Realized, Teacher Changed, Hours Changed, Match); the planning itself stays a plan. Two more smart buttons open the realization recap per teacher (the teaching, homeroom, picket, extracurricular and coaching hours, plan against realization, per term, against the mandatory weekly hours; other modules add the realization of their duty by extending the source queries of the view) and per subject (the teacher need, plan against realization, per term). A done planning generates the draft school teaching assignments of one term from its teaching lines, with a report of what was made and skipped. A done planning also applies its homeroom teachers of one term to the school homerooms, with a report: missing homerooms are made as drafts, the teacher of a draft homeroom is filled or overwritten, and a homeroom that is already confirmed or running is left as it is and only reported; the homeroom form shows the planning lines it was applied from. The homeroom teachers are planned on their own Homeroom Teachers tab, one row per class and term, with the employee (empty when vacant), the hours and a status that compares the plan with the school homeroom (Vacant Plan, Not Applied, Match, Teacher Changed); a smart button opens the homeroom realization, one row per term and class with the planned and the actual homeroom teacher and a status (Homeroom Without Plan, Vacant Plan, Not Applied, Teacher Changed, Match); the homeroom teacher type of the school is no longer accepted as an additional assignment line, and the homeroom plan hours of the teacher recap come from this tab; the Generate Rows button fills the tab from the classes of the school and the terms of the academic year without duplicates, and the hours of the homeroom type of the school are averaged over the terms in the workload, with one position per class and teacher in the formation. The picket hours per week of the workload are the final hours of the picket lines counted per week, which come from the import of the duty roster; the school no longer has a picket hours per day setting. Picket lines counted per day that already exist no longer add weekly hours (they were multiplied by that setting before); they only appear in the assignment hours per day. All school fields are optional, so
plannings without school data keep working as before. Subjects that students choose (religion, student or individual rules of the curriculum) are planned as subject class groups: a line counts students, group capacity and number of groups, the students are projected from the previous year and can be reloaded from the enrollments, the teaching assignments are made for the study groups, the realization recaps include them, and a special needs teacher job position of the school can be set for the individual ones.
A curriculum line with sub subjects generates one teaching line per sub subject, with the manpower weekly hours of
the line split over the sub subjects by their weekly hours. Each teaching line has its own main teacher, the
teaching assignments generated from it carry the sub subject, the surplus of subject class groups is reported per
sub subject, and the teaching realization is compared per sub subject.


Work Instruction
================

* `Create Manpower Planning <docs/manpower_planning/index.html>`_
* `Edit Manpower Planning <docs/manpower_planning/index.html>`_
* `Generate Teaching Assignment <docs/manpower_planning/index.html>`_
* `Generate Sub Subject Teaching and Teaching Assignments <docs/manpower_planning/index.html>`_
* `Generate Teaching Lines from Curriculum <docs/manpower_planning/index.html>`_
* `Generate Homeroom Rows <docs/manpower_planning/index.html>`_
* `Apply Homeroom Teacher <docs/manpower_planning/index.html>`_
* `Print Manpower Planning Summary <docs/manpower_planning/index.html>`_
* `View Teaching Realization <docs/manpower_planning/index.html>`_
* `View Teacher Realization <docs/manpower_planning/index.html>`_
* `View Homeroom Realization <docs/manpower_planning/index.html>`_
* `View Subject Realization <docs/manpower_planning/index.html>`_
* `Create Assignment Type <docs/manpower_planning_assignment_type/index.html>`_
* `Edit Assignment Type <docs/manpower_planning_assignment_type/index.html>`_
* `Delete Assignment Type <docs/manpower_planning_assignment_type/index.html>`_


Installation
============

To install this module, you need to:

1.  Clone the branch 14.0 of the repository https://github.com/open-synergy/ssi-hr-manpower-planning
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *HR - Manpower Planning - School*
6.  Install the module


Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/open-synergy/ssi-hr-manpower-planning/issues>`_. In case of trouble, please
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
