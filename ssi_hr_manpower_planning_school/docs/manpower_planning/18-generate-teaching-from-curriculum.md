# Generate Teaching Lines from Curriculum

> **Module:** `ssi_hr_manpower_planning_school`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: User_\
> **State:** `draft`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status of the planning is **Draft**.
- **Record:** **Curriculums** is filled on the **School** tab of the planning, with
  school curriculums of the planning **School**. The button is not shown without it.
- **Data:** The curriculums have lines with weekly hours, and the classes of the
  planning school exist for the grades of those lines (optional; nothing is generated
  without them).
- **Module:** `ssi_hr_manpower_planning_school` is installed.
- **Access:** user in group _Manpower Planning: User_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the draft planning to fill.
3. Click the **Generate from Curriculum** button.

## Post-Condition

- The planning is displayed again.
- One line is added to the **Teaching** tab for each line of the curriculums that has
  yearly hours:
  - **Subject** and **Grade** are the subject and the grade of the curriculum line.
  - **Load Basis** follows the category rule of the curriculum line: **Subject Class
    Group** when students take the subject by religion, student choice or individual
    choice, otherwise **Class Group**.
  - **Classes** are all the classes of the planning school that have that grade. A
    **Subject Class Group** line has no class.
  - On a **Subject Class Group** line, **Students** is projected from the previous
    academic year: the students of the grade below who chose the subject in its last
    semester (student and individual choice), or who have the religion of the subject
    (religion). It is 0 for the first grade or without data. **Group Capacity** is taken
    from the category rule, and **Number of Groups** follows from both.
  - **Weekly Hours per Class** is the yearly intracurricular and co-curricular hours of
    the curriculum line together, divided by all the effective weeks of the grade and
    rounded to a whole number. Blocks and intracurricular weeks are not used, so this
    figure can differ from the **Weekly Hours** of the curriculum line.
  - **Teacher** is empty, so the line is vacant. Select the teacher on the line.
  - **Curriculum Line** is the curriculum line the plan line was generated from.
- A curriculum line is skipped when this figure is 0 (for example guidance counseling),
  when the planning already has a **Teaching** line with the same subject and grade, or
  when the planning school has no class of that grade (a **Class Group** line).
- Generating again adds nothing for the lines already present. Existing lines are never
  changed or removed.
- The added lines are locked: **Subject**, **Grade**, **Classes** and **Weekly Hours per
  Class** are read-only on them, so the figures stay in line with the curriculum.
  **Teacher** and **Co-Teacher** stay editable. To adjust the hours of such a line,
  enter **Correction Hours**; **Final Weekly Hours** is **Total Weekly Hours** plus the
  correction.

- **Reload from Enrollment** on the **Teaching** tab replaces **Students** of every
  **Subject Class Group** line with the students who actually chose the subject in the
  academic year of the planning (the highest semester count). It is shown only on a
  draft planning with a **School** and an **Academic Year**.

## Validation

- Generating fails **if** the planning is not **Draft** or has no **Curriculums**.
- Generating fails **if** a generated line breaks a rule of the **Teaching** tab, such
  as a class that another line of the same subject in the planning already uses.
