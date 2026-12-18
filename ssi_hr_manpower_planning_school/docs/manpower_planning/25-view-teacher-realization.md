# View Teacher Realization

> **Module:** `ssi_hr_manpower_planning_school`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: Viewer_\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** **School** and **Academic Year** are filled on the **School** tab of the
  planning. The **Teacher Realization** button is not shown without a school.
- **Data:** The **Teaching** tab or the **Additional Assignments** tab of the planning
  has lines with an employee. The academic year of the planning has at least one term
  (semester).
- **Data:** The school teaching assignments and the open homerooms of the same school
  and terms are optional. Without them the realization columns show 0.
- **Config:** The school has the **Teacher Mandatory Weekly Hours** and the **MPP
  Homeroom Teacher Type** set, otherwise the mandatory hours and the homeroom
  realization are 0.
- **Module:** `ssi_hr_manpower_planning_school` is installed.
- **Access:** user in group _Manpower Planning: Viewer_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the planning.
3. Read the **Teacher Realization** button in the button box at the top of the form. The
   number is the count of rows of the planning, one per employee and term.
4. Click the **Teacher Realization** button.
5. Read the list. It is filtered on the planning. Use the **Lack** or **Excess** filter
   to see the employees who are below or above the mandatory hours, and group by
   **Semester** or **Employee**.
6. Click the pivot view button to see the planned and the realized total hours per
   employee and term.

## Post-Condition

- The list shows one row per term of the academic year and employee, with the plan and
  the realization hours of the teaching, the homeroom teacher duty, the picket, the
  extracurricular, the achievement coaching, and the plan hours of the other duties.
- The teaching plan is the final weekly hours of the teaching lines of the employee,
  counted in every term. The teaching realization is the weekly hours of the active main
  lines of the school teaching assignments of the term; co-teaching is not counted on
  either side.
- The additional duty plan is the final hours of the assignment lines counted per week;
  a line with dates is counted only in the terms it overlaps. The homeroom realization
  is the default hours of the homeroom teacher type for each open homeroom of the term.
- The **Mandatory Weekly Hours** is the school figure for an employee who teaches in the
  term, otherwise 0. **Lacking** and **Excess** compare the total realization hours with
  it.
- The picket, extracurricular and coaching realization stay 0 until the module that
  records that duty is installed.
- The planning itself is not changed: the realization is only read, never written back.

## Validation

- The rows cannot be edited: the list is read only, and a user cannot write it.
- A planning without a **School** or an **Academic Year** has no row, and its button
  shows 0 and is not shown without a school.
