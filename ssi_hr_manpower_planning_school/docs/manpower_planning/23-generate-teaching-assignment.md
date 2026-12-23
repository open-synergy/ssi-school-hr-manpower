# Generate Teaching Assignment

> **Module:** `ssi_hr_manpower_planning_school`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: User_ who is also in group _School Teaching
> Assignment: User_\
> **State:** `done`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status of the planning is **Done**.
- **Record:** **School** and **Academic Year** are filled on the **School** tab of the
  planning. The button is not shown without them.
- **Data:** The **Teaching** tab of the planning has lines with a **Teacher** and with
  **Classes**. A vacant line (no teacher) is skipped.
- **Data:** A **Subject Class Group** line needs subject class groups of the same
  subject and grade in the selected term (optional; missing ones are reported).
- **Data:** The school homerooms of the classes exist for the selected term (optional; a
  class without a homeroom is skipped and reported). Cancelled homerooms do not count.
- **Module:** `ssi_hr_manpower_planning_school` is installed.
- **Access:** user in groups _Manpower Planning: User_ and _School Teaching Assignment:
  User_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the planning whose status is **Done**.
3. Click the **Generate Teaching Assignment** button.
4. In the wizard that appears, fill in the fields:
   - **Academic Term** _(required)_: Select the term (semester) the teaching assignments
     are made for. Only the terms of the **Academic Year** of the planning are listed.
5. Click **Generate**.

## Post-Condition

- The wizard stays open and shows the **Result** report. The same report is posted in
  the chatter of the planning. Click **Close** to leave the wizard.
- For each teacher of the **Teaching** tab, one teaching assignment in status **Draft**
  exists in the selected term. It has one **Main** line per class of the plan line, with
  the subject and the weekly hours of the plan line. The **Co-Teacher** of the plan line
  gets **Assistant** lines in the same way, with the same weekly hours.
- A **Subject Class Group** line gets one **Main** line per group of the term that has
  no main teacher, by group name, up to its **Number of Groups**, with the group instead
  of a homeroom, plus the **Assistant** lines of the **Co-Teacher**. The groups are
  shown on the plan line as **Subject Class Groups**.
- A teacher that already has a **Draft** teaching assignment in the term gets the new
  lines added to that assignment, and the report lists the teacher under the lines
  added.
- An employee that has no teacher record gets one, named after the employee and with the
  code `/`. Fill in the code on the teacher afterwards. The report lists the new
  teacher.
- The generated lines are shown on the plan line as **Teaching Assignment Lines**.
- The report lists what was skipped:
  - a teacher whose teaching assignment in the term is not **Draft**, with its status;
  - a class without a homeroom in the term;
  - a homeroom or group and subject that already has a main teacher in another teaching
    assignment, or that the teacher already teaches;
  - **Groups not formed yet**: the number of groups the plan line still lacks;
  - **Groups without plan**: groups of the term beyond the planned number of groups;
  - the vacant lines.
- Lines already linked to the plan line are skipped without a report entry, so running
  the wizard again adds nothing. Existing teaching assignments are never confirmed,
  changed or removed.

## Validation

- The generation fails **if** the planning is not **Done**, has no **School** or
  **Academic Year**, or the selected term is not a term of that year.
