# Generate Homeroom Rows

> **Module:** `ssi_hr_manpower_planning_school`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: User_\
> **State:** `draft`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status of the planning is **Draft**.
- **Record:** **School** and **Academic Year** are filled on the **School** tab of the
  planning. The button is not shown without a school.
- **Config:** The school has an **MPP Homeroom Teacher Type** (assignment type of the
  category **Additional Duty**, counted per week). Its **Default Hours** become the
  hours of the generated rows.
- **Data:** The school has active classes, and the academic year has terms (optional;
  nothing is generated without them). Archived classes are skipped.
- **Module:** `ssi_hr_manpower_planning_school` is installed.
- **Access:** user in group _Manpower Planning: User_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the draft planning to fill.
3. Click the **Homeroom Teachers** tab.
4. Click the **Generate Rows** button above the table.

## Post-Condition

- The planning is displayed again, on the **Homeroom Teachers** tab.
- One row is added for each active class of the school and each term of the academic
  year of the planning:
  - **Semester**, **Grade** and **Class** are the term, the grade and the class.
  - **Employee** is empty, so the row is vacant. Select the homeroom teacher on the row.
  - **Hours** is the default hours of the MPP Homeroom Teacher Type of the school.
  - **Homeroom** and **Actual Teacher** are empty until the plan is applied to a school
    homeroom, and **Status** is **Vacant Plan**.
- A class and term that already has a row is skipped, so generating again adds nothing.
  Existing rows are never changed or removed.

## Validation

- Generating fails **if** the planning is not **Draft**, has no **School** or **Academic
  Year**, or the school has no **MPP Homeroom Teacher Type**.
- A row fails to save **if** the same class and term already has a row in the planning,
  or the term is not a term of the academic year of the planning.
