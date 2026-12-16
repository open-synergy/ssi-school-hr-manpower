# Import Homeroom Teachers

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
  hours of the imported lines.
- **Data:** The school homerooms of the planning school and academic year exist with
  status **On Progress** (optional; nothing is imported without them). Homerooms in any
  other status, of another school or of another academic year are skipped.
- **Module:** `ssi_hr_manpower_planning_school` is installed.
- **Access:** user in group _Manpower Planning: User_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the draft planning to fill.
3. Click the **Import Homeroom Teachers** button.

## Post-Condition

- The planning is displayed again.
- One line is added to the **Additional Assignments** tab for each class and homeroom
  teacher of the academic year of the planning. Homerooms of the same class and teacher
  in different terms share one line:
  - **Assignment Type** is the MPP Homeroom Teacher Type of the school.
  - **Employee** is the employee of the homeroom teacher. The line is vacant when the
    homeroom has no teacher, or its teacher has no employee.
  - **Hours** is the default hours of the assignment type, and **Number of Classes** is
    1.
  - **Homerooms** shows the homerooms the line was imported from (a hidden column of the
    list, shown on the line form).
- The added lines are locked: **Assignment Type**, **Employee**, **Hours** and **Number
  of Classes** are read-only on them, so the figures stay in line with the homeroom. To
  adjust the hours of such a line, enter **Correction Hours**; **Final Hours** is
  **Hours** plus the correction.
- Homerooms already linked to a line of the planning are skipped, so importing again
  adds nothing. A homeroom of a class and teacher that already have an imported line is
  added to that line instead of a new line. Existing lines are never changed or removed.

## Validation

- The import fails **if** the planning is not **Draft**, has no **School** or **Academic
  Year**, or the school has no **MPP Homeroom Teacher Type**.
