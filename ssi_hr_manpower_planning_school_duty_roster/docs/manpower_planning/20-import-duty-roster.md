# Import Duty Roster

> **Module:** `ssi_hr_manpower_planning_school_duty_roster`\
> **Extends:** `ssi_hr_manpower_planning_school` — model `manpower_planning`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: User_\
> **State:** `draft`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status of the planning is **Draft**.
- **Record:** **School** and **Academic Year** are filled on the planning. The button is
  not shown without a school.
- **Config:** The school has an **MPP Picket Type** (assignment type of the category
  **Picket**, counted per week).
- **Data:** A duty roster of the planning school and academic year exists, with lines
  that have **Duty Days per Week** and **Daily Hours** (optional; nothing is imported
  without a duty roster). A cancelled roster, a roster of another school or of another
  academic year is skipped.
- **Module:** `ssi_hr_manpower_planning_school_duty_roster` is installed.
- **Access:** user in group _Manpower Planning: User_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the draft planning to fill.
3. Click the **Import Duty Roster** button.

## Post-Condition

- The planning is displayed again.
- One line is added to the **Additional Assignments** tab for each line of the duty
  roster:
  - **Assignment Type** is the MPP Picket Type of the school.
  - **Employee** is the employee of the duty roster line. The line is vacant when the
    duty roster line is vacant.
  - **Hours** is **Duty Days per Week** times **Daily Hours** of the duty roster line.
  - **Notes** is the name of the duty position, and **Date Start** and **Date End** are
    the dates of the duty roster line (both are hidden columns of the list, shown on the
    line form).
  - **Duty Roster Line** shows the duty roster line the line was imported from (a hidden
    column of the list, shown on the line form).
- The added lines are locked: **Assignment Type**, **Employee** and **Hours** are
  read-only on them, so the figures stay in line with the duty roster. To adjust the
  hours of such a line, enter **Correction Hours**; **Final Hours** is **Hours** plus
  the correction.
- A picket line cannot be added by hand: the **Assignment Type** list of a new line does
  not offer the picket types, and a picket line that is not linked to a duty roster line
  is rejected.
- Duty roster lines already linked to a line of the planning are skipped, so importing
  again adds nothing. Existing lines are never changed or removed.

## Validation

- The import fails **if** the planning is not **Draft**, has no **School** or **Academic
  Year**, or the school has no **MPP Picket Type**.
