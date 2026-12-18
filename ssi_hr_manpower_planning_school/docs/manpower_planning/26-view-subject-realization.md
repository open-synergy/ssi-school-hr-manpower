# View Subject Realization

> **Module:** `ssi_hr_manpower_planning_school`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: Viewer_\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** **School** and **Academic Year** are filled on the **School** tab of the
  planning. The **Subject Realization** button is not shown without a school.
- **Data:** The **Teaching** tab of the planning has lines with a subject. The academic
  year of the planning has at least one term (semester).
- **Data:** The school teaching assignments of the same school and terms are optional.
  Without them the realization hours and teacher need are 0.
- **Config:** The school has the **Teacher Mandatory Weekly Hours** set, otherwise the
  teacher need is 0.
- **Module:** `ssi_hr_manpower_planning_school` is installed.
- **Access:** user in group _Manpower Planning: Viewer_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the planning.
3. Read the **Subject Realization** button in the button box at the top of the form. The
   number is the count of rows of the planning, one per subject and term.
4. Click the **Subject Realization** button.
5. Read the list. It is filtered on the planning; group by **Semester** or **Subject**.
6. Click the pivot view button to see the planned and the realized teacher need per
   subject and term.

## Post-Condition

- The list shows one row per term of the academic year and subject, with the plan weekly
  hours, the realization weekly hours, the mandatory weekly hours, the plan and
  realization teacher need and their difference.
- The plan hours are the final weekly hours of the teaching lines of the subject,
  counted in every term. The realization hours are the weekly hours of the active main
  lines of the school teaching assignments that teach the subject in the term.
- The teacher need is the hours divided by the mandatory weekly hours of the school, and
  it is 0 when the school has no mandatory hours.
- The planning itself is not changed: the realization is only read, never written back.

## Validation

- The rows cannot be edited: the list is read only, and a user cannot write it.
- A planning without a **School** or an **Academic Year** has no row, and its button
  shows 0 and is not shown without a school.
