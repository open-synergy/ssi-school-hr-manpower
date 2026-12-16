# Import Talent Development Coaches

> **Module:** `ssi_hr_manpower_planning_school_talent_development`\
> **Extends:** `ssi_hr_manpower_planning_school` — model `manpower_planning`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: User_\
> **State:** `draft`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status of the planning is **Draft**.
- **Record:** **School**, **Academic Year**, **Date Start** and **Date End** are filled
  on the planning. The button is not shown without a school.
- **Config:** The school has an **MPP Academic Coaching Type** (assignment type of the
  category **Academic Achievement Coaching**, counted per week) when the talent
  developments of the import are academic, and an **MPP Non-Academic Coaching Type**
  (category **Non-Academic Achievement Coaching**, counted per week) when they are
  non-academic.
- **Data:** The talent developments of the planning school and academic year exist with
  status **On Progress**, and their training sessions fall in the period of the planning
  (optional; nothing is imported without talent developments). Talent developments in
  any other status, of another school or of another academic year are skipped.
- **Data:** The talent developments have coaches that are school teachers. Coaches that
  are external persons are not imported.
- **Module:** `ssi_hr_manpower_planning_school_talent_development` is installed.
- **Access:** user in group _Manpower Planning: User_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the draft planning to fill.
3. Click the **Import Talent Development Coaches** button.

## Post-Condition

- The planning is displayed again.
- One line is added to the **Additional Assignments** tab for each talent program and
  teacher employee of the talent developments of the academic year of the planning.
  Talent developments of the same program and teacher in different terms share one line:
  - **Assignment Type** is the MPP Academic Coaching Type of the school for an academic
    program and the MPP Non-Academic Coaching Type for a non-academic program.
  - **Employee** is the employee of the teacher. The line is vacant when the teacher has
    no employee.
  - **Position** is **Coach**.
  - **Hours** is the weekly hours of the training sessions of the talent developments of
    the line: the hours of the sessions that fall between **Date Start** and **Date
    End** of the planning, divided by the number of weeks of the period and rounded to a
    whole number. Cancelled sessions are not counted; draft and done sessions are.
  - **Number of Classes** is 1.
  - **Talent Development Coaches** shows the coaches the line was imported from (a
    hidden column of the list, shown on the line form).
- A talent development without any coach adds one vacant line for its program (no
  employee, position **Coach**). **Talent Developments** shows the talent development on
  the line form.
- The added lines are locked: **Assignment Type**, **Employee**, **Position**, **Hours**
  and **Number of Classes** are read-only on them, so the figures stay in line with the
  sessions. To adjust the hours of such a line, enter **Correction Hours**; **Final
  Hours** is **Hours** plus the correction.
- Coaches and talent developments already linked to a line of the planning are skipped,
  so importing again adds nothing. A coach of a program and teacher that already have an
  imported line is added to that line, and the **Hours** of the line are calculated
  again from all of its links; the correction hours stay. Existing lines are never
  changed or removed otherwise.

## Validation

- The import fails **if** the planning is not **Draft**, or has no **School**,
  **Academic Year** or period.
- The import fails **if** the talent developments include a talent type for which the
  school has no assignment type; the message names the empty school setting.
