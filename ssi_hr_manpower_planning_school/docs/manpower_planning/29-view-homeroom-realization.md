# View Homeroom Realization

> **Module:** `ssi_hr_manpower_planning_school`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: Viewer_\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** **School** and **Academic Year** are filled on the **School** tab of the
  planning. The **Homeroom Realization** button is not shown without a school.
- **Data:** The **Homeroom Teachers** tab of the planning has lines with a class and a
  term. The academic year of the planning has at least one term (semester).
- **Data:** The school homerooms of the same school and terms are optional. Without them
  every planned class is shown as not applied. Cancelled homerooms do not count.
- **Module:** `ssi_hr_manpower_planning_school` is installed.
- **Access:** user in group _Manpower Planning: Viewer_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the planning.
3. Read the **Homeroom Realization** button in the button box at the top of the form.
   The number is the count of rows that are not _Match_.
4. Click the **Homeroom Realization** button.
5. Read the list. It is filtered on the planning and on **Not Match**, so only the rows
   that differ from the plan are shown. Remove the **Not Match** filter to see every
   row.

## Post-Condition

- The list shows one row per term of the academic year and class, with the **Planned
  Teacher**, **Actual Teacher**, **Homeroom**, **Homeroom State** and **Status**.
- The **Status** of a row is the first one that applies:
  - **Homeroom Without Plan**: the school has a homeroom for the class and the term but
    the planning does not plan the class;
  - **Vacant Plan**: the planned line has no employee;
  - **Not Applied**: the class is planned but has no homeroom yet;
  - **Teacher Changed**: another employee than the planned one leads the homeroom;
  - **Match**: the planned employee leads the homeroom.
- A change of homeroom teacher in the middle of a term is only shown as **Teacher
  Changed**; it is not made from the planning.
- The planning itself is not changed: the realization is only read from the school
  homerooms, never written back to the planning.

## Validation

- The rows cannot be edited: the list is read only, and a user cannot write it.
- A planning without a **School** or an **Academic Year** has no row, and its button is
  not shown without a school.
