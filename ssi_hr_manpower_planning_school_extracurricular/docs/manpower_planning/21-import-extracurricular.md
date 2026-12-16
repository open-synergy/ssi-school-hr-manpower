# Import Extracurricular Coaches

> **Module:** `ssi_hr_manpower_planning_school_extracurricular`\
> **Extends:** ssi*hr_manpower_planning_school — model `manpower_planning`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group \_Manpower Planning: User*\
> **State:** `draft`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status of the planning is **Draft**.
- **Record:** **School**, **Academic Year**, **Date Start** and **Date End** are filled
  on the planning. The button is not shown without a school.
- **Config:** The school has an **MPP Extracurricular Type** (assignment type of the
  category **Extracurricular Coach**, counted per week).
- **Data:** The extracurricular offerings of the planning school and academic year exist
  with status **On Progress** or **Done**, and their scheduled sessions fall in the
  period of the planning (optional; nothing is imported without offerings). Offerings in
  any other status, of another school or of another academic year are skipped.
- **Data:** The offerings have instructors that are school teachers. Instructors that
  are external contacts are not imported.
- **Module:** `ssi_hr_manpower_planning_school_extracurricular` is installed.
- **Access:** user in group _Manpower Planning: User_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the draft planning to fill.
3. Click the **Import Extracurricular Coaches** button.

## Post-Condition

- The planning is displayed again.
- One line is added to the **Additional Assignments** tab for each extracurricular,
  teacher employee and role of the offerings of the academic year of the planning.
  Offerings of the same extracurricular, teacher and role in different terms share one
  line:
  - **Assignment Type** is the MPP Extracurricular Type of the school.
  - **Employee** is the employee of the teacher. The line is vacant when the teacher has
    no employee.
  - **Position** is **Coach** for a head instructor and **Assistant Coach** for an
    assistant instructor.
  - **Hours** is the weekly hours of the sessions of the offerings of the line: the
    hours of the sessions that are not cancelled and fall between **Date Start** and
    **Date End** of the planning, divided by the number of weeks of the period and
    rounded to a whole number.
  - **Number of Classes** is the largest number of active groups of one offering of the
    line. An offering without any active group counts as one class.
  - **Extracurricular Instructors** shows the instructors the line was imported from (a
    hidden column of the list, shown on the line form).
- An offering without any instructor adds one vacant line for its extracurricular (no
  employee, position **Coach**). **Extracurricular Offerings** shows the offering on the
  line form.
- The added lines are locked: **Assignment Type**, **Employee**, **Position**, **Hours**
  and **Number of Classes** are read-only on them, so the figures stay in line with the
  sessions. To adjust the hours of such a line, enter **Correction Hours**; **Final
  Hours** is **Hours** plus the correction.
- Instructors and offerings already linked to a line of the planning are skipped, so
  importing again adds nothing. An instructor of an extracurricular, teacher and role
  that already have an imported line is added to that line, and the **Hours** and the
  **Number of Classes** of the line are calculated again from all of its links; the
  correction hours stay. Existing lines are never changed or removed otherwise.

## Validation

- The import fails **if** the planning is not **Draft**, has no **School**, **Academic
  Year** or period, or the school has no **MPP Extracurricular Type**.
