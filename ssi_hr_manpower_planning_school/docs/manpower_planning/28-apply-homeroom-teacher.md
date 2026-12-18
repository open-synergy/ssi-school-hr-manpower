# Apply Homeroom Teacher

> **Module:** `ssi_hr_manpower_planning_school`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: User_ who is also in group _School Homeroom:
> User_\
> **State:** `done`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status of the planning is **Done**.
- **Record:** **School** and **Academic Year** are filled on the **School** tab of the
  planning. The button is not shown without them.
- **Data:** The **Homeroom Teachers** tab of the planning has lines of the term to
  apply. A vacant line (no employee) is skipped.
- **Data:** The school homerooms of the classes for the selected term (optional; a class
  without a homeroom gets a new draft homeroom). Cancelled homerooms do not count.
- **Module:** `ssi_hr_manpower_planning_school` is installed.
- **Access:** user in groups _Manpower Planning: User_ and _School Homeroom: User_.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the planning whose status is **Done**.
3. Click the **Apply Homeroom Teacher** button.
4. In the wizard that appears, fill in the fields:
   - **Academic Term** _(required)_: Select the term (semester) the homeroom teachers
     are applied for. Only the terms of the **Academic Year** of the planning are
     listed.
5. Click **Apply**.

## Post-Condition

- The wizard stays open and shows the **Result** report. The same report is posted in
  the chatter of the planning. Click **Close** to leave the wizard.
- For each line of the selected term with an employee, the homeroom of the class has the
  employee as its teacher:
  - a class without a homeroom gets a new homeroom in status **Draft**, with the
    capacity of the class, and the report lists it under the homerooms created;
  - a **Draft** homeroom without a teacher gets the employee as its teacher;
  - a **Draft** homeroom with another teacher gets the employee as its teacher instead,
    and the report names the old and the new teacher under the overwritten teachers;
  - a **Draft** homeroom that already has the employee as its teacher is left as it is.
- Each homeroom that was filled, made or overwritten gets a message in its chatter that
  the homeroom teacher was filled from the planning.
- An employee that has no teacher record gets one, named after the employee and with the
  code `/`. Fill in the code on the teacher afterwards. The report lists the new
  teacher.
- The homeroom is shown on the line as **Homeroom**, and the **Homeroom** form shows the
  plan line it was applied from.
- The report lists what was left as it is:
  - a homeroom that is not a **Draft** is never changed. The report lists it with its
    status, and with the old and the planned teacher when they differ. Replace the
    homeroom teacher of a running homeroom with a teacher change document, not here;
  - a class with more than one homeroom in the term, which is not linked to the line;
  - the vacant lines.
- Running the wizard again makes no second homeroom and no second teacher.

## Validation

- The apply fails **if** the planning is not **Done**, or has no **School** or
  **Academic Year**.
- The apply fails **if** the selected term is not a term of the academic year of the
  planning.
