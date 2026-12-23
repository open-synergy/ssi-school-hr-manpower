# View Teaching Realization

> **Module:** `ssi_hr_manpower_planning_school`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: Viewer_\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** **School** and **Academic Year** are filled on the **School** tab of the
  planning. The **Teaching Realization** button is not shown without a school.
- **Data:** The **Teaching** tab of the planning has lines with **Classes** or of load
  basis **Subject Class Group**. The academic year of the planning has at least one term
  (semester).
- **Data:** The school teaching assignments of the same school and terms are optional.
  Without them every planned class is shown as not realized.
- **Module:** `ssi_hr_manpower_planning_school` is installed.
- **Access:** user in group _Manpower Planning: Viewer_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the planning.
3. Read the **Teaching Realization** button in the button box at the top of the form.
   The number is the count of rows that are not _Match_.
4. Click the **Teaching Realization** button.
5. Read the list. It is filtered on the planning and on **Not Match**, so only the rows
   that differ from the plan are shown. Remove the **Not Match** filter to see every
   row.
6. Click the pivot view button to see the planned and the actual hours per term and
   subject.

## Post-Condition

- The list shows one row per term of the academic year, subject and class, and one row
  per term, subject and grade for the subject class groups, with the **Planned Groups**,
  **Actual Groups**, the **Planned Teacher**, **Actual Teacher**, **Planned Hours**,
  **Actual Hours**, **Difference** and **Status**.
- The **Status** of a row is the first one that applies:
  - **Vacant Plan**: the planned teaching line has no teacher;
  - **Unplanned**: the class is assigned a subject that the planning does not plan;
  - **Not Realized**: the planning plans it but no active main teaching assignment line
    teaches it in the term;
  - **Group Count Changed**: the number of groups with a main teacher differs from the
    number of groups planned;
  - **Teacher Changed**: another employee than the planned teacher teaches it;
  - **Hours Changed**: the weekly hours of the assignment differ from the plan;
  - **Match**: nothing differs.
- The planning itself is not changed: the realization is only read from the teaching
  assignments, never written back to the planning.

## Validation

- The rows cannot be edited: the list is read only, and a user cannot write it.
- A planning without a **School** or an **Academic Year** has no row, and its button
  shows 0 and is not shown without a school.
