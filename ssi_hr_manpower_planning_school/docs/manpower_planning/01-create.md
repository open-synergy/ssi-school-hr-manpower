# Create Manpower Planning

> **Module:** `ssi_hr_manpower_planning_school`\
> **Extends:** ssi_hr_manpower_planning — model `manpower_planning`, aksi `01-create`

## Additional Pre-Condition

- **Module:** `ssi_hr_manpower_planning_school` is installed.
- **Data:** The school and academic year the planning is made for exist (optional).
- **Data:** The school has school curriculums that are **On Progress**, one per grade
  (optional). They are filled in the **Curriculums** field when the school or the
  academic year is selected.
- **Data:** The subjects with their applicable grades, the grades, the classes of the
  school and the teachers exist (needed for the **Teaching** tab).
- **Data:** The assignment types exist (needed for the **Additional Assignments** tab).

## Additional Fields

When this module is installed, the planning form gains four tabs after **Summary**. All
of the new fields are optional, so a planning without school data is still valid.

On the **School** tab:

- **School**: Select the school unit the planning is made for.
- **School Branch**: Automatically filled from **School**. Read-only.
- **Academic Year**: Select the academic year. **Date Start** and **Date End** in the
  header are automatically filled from the academic year. Change if needed.
- **Curriculums**: Automatically filled with all the school curriculums that are **On
  Progress** for the selected **School** and **Academic Year**, one per grade, and left
  empty when there is none. Remove or add tags if needed; only the **On Progress**
  curriculums of the school (and of the academic year, when it is selected) are listed.
  Leave it empty for a planning that does not follow a curriculum, for example a
  planning of non-teacher staff.

On the **Teaching** tab, click **Add a line**. Repeat the following steps as many times
as needed:

- **Subject** _(required)_: Select the subject taught. It must be applicable to the
  selected grade.
- **Grade** _(required)_: Select the grade the subject is taught on.
- **Load Basis** _(required)_: **Class Group** (default) counts the classes of the line.
  **Subject Class Group** counts groups of students who chose the subject.
- **Classes**: Select the classes of the grade that are taught. Only the classes of the
  selected **School** are listed. A class can be used by only one line of the same
  subject. Read-only on a **Subject Class Group** line.
- **Weekly Hours per Class** _(required)_: Enter the lesson hours per week in each
  class. It must be at least 1.
- **Students**: Enter the projected number of students. Used only by a **Subject Class
  Group** line.
- **Group Capacity**: Enter the most students of one group. 0 puts all the students in
  one group. It cannot be negative. Used only by a **Subject Class Group** line.
- **Number of Groups**: Automatically calculated as **Students** divided by **Group
  Capacity**, rounded up (0 when there is no student). Change it if needed. Used only by
  a **Subject Class Group** line.
- **Total Classes**: Automatically counted from **Classes**. Read-only.
- **Total Weekly Hours**: Automatically calculated as **Weekly Hours per Class** times
  **Total Classes**, or times **Number of Groups** on a **Subject Class Group** line.
  Read-only.
- **Correction Hours**: Enter a correction of **Total Weekly Hours**. It can be
  negative; leave 0 when no correction is needed. The final hours cannot be negative.
- **Final Weekly Hours**: Automatically calculated as **Total Weekly Hours** plus
  **Correction Hours**. Read-only. The workload and the printed report use this figure.
- **Teacher**: Select the employee who teaches. Leave empty when the line is vacant.
- **Subject Class Groups**: Shown as tags. Filled with the groups the teaching
  assignments of the line were generated for. Read-only.
- **Co-Teacher**: Select the employee who assists the teacher. It must be a different
  employee than the teacher.
- **Teaching Assignment Lines**: Shown as tags at the end of the line. Filled with the
  lines of the teaching assignments generated from the line (see the Generate Teaching
  Assignment work instruction); leave it empty for a manual line. A line can also be
  generated from the curriculum (see the Generate Teaching Lines from Curriculum work
  instruction). On such a line the **Subject**, **Grade**, **Classes** and **Weekly
  Hours per Class** are read-only, and so are the **Teacher** and **Co-Teacher** of a
  line with generated teaching assignment lines; use **Correction Hours** to adjust the
  figure.
- **Curriculum Line**: Shown at the end of the line. Filled when the line is generated
  from the curriculum. Read-only.

On the **Additional Assignments** tab, click **Add a line**. Repeat the following steps
as many times as needed:

- **Assignment Type** _(required)_: Select the assignment type.
- **Category**: Automatically filled from **Assignment Type**. Read-only.
- **Hour Basis**: Automatically filled from **Assignment Type**. Read-only.
- **Employee**: Select the employee who holds the assignment. Leave empty when the line
  is vacant.
- **Position**: Select Coach or Assistant Coach. Shown only for the achievement coaching
  and extracurricular categories.
- **Hours**: Automatically filled from the default hours of **Assignment Type**. Change
  if needed. On a line created by an import, **Assignment Type**, **Employee**,
  **Position**, **Hours** and **Number of Classes** are read-only.
- **Correction Hours**: Enter a correction of **Hours**. It can be negative; leave 0
  when no correction is needed. The final hours cannot be negative.
- **Final Hours**: Automatically calculated as **Hours** plus **Correction Hours**.
  Read-only. The workload and the printed report use this figure.
- **Number of Classes**: Enter the number of classes handled. Shown only for the
  achievement coaching and extracurricular categories.

## Modified Validation

- Saving a **Teaching** line fails **if** the group capacity is negative, the subject is
  not applicable to the grade, the weekly hours per class are lower than 1, the
  co-teacher is the same employee as the teacher, or a class is already used by another
  line of the same subject in the planning.

## Additional Post-Condition

- The **Teaching** tab shows a warning when a semester of the academic year already has
  more subject class groups of a subject and grade than the **Number of Groups** planned
  for them. It does not block saving.

- The **Workload** tab lists, per employee, the teaching hours, the number of
  co-teaching lines, the additional assignment hours per week and per day, and the total
  weekly hours. It is read-only and is recalculated from the lines. Lines without an
  employee are left out.
