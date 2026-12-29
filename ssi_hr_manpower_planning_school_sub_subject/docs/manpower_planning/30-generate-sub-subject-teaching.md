# Generate Sub Subject Teaching and Teaching Assignments

> **Module:** `ssi_hr_manpower_planning_school_sub_subject`\
> **Model:** `manpower_planning`\
> **Menu:** Human Resource > Manpower Planning > Manpower Plannings\
> **Actor:** user in group _Manpower Planning: User_ who may approve the planning and is
> also in group _School Teaching Assignment: User_\
> **State:** `draft`\
> **Requires:** `01-create`

## Pre-Condition

- **Record:** Status of the planning is **Draft**.
- **Record:** **School**, **Academic Year** and **Curriculums** are filled on the
  **School** tab of the planning.
- **Data:** The curriculum is **On Progress** and has a line with **Sub Subjects**.
- **Data:** The planning school has a class of the grade of that line and a homeroom of
  the class in a term of the academic year.
- **Data:** An employee exists for each sub subject that will be taught.
- **Config:** The approval and policy configuration of the manpower planning is set up.
- **Module:** `ssi_hr_manpower_planning_school_sub_subject` is installed.
- **Access:** user in groups _Manpower Planning: User_ and _School Teaching Assignment:
  User_, with the right to approve the planning.

## Flow

1. Open the **Human Resource > Manpower Planning > Manpower Plannings** menu.
2. Open the draft planning.
3. Click the **Generate from Curriculum** button.
4. Click **Edit** and, on the **Teaching** tab, fill in the fields of each sub subject
   line:
   - **Teacher** _(required to generate an assignment)_: Select the teacher of the sub
     subject of the line.
5. Click **Save**.
6. Click the **Confirm** button and click **OK** on the confirmation dialog.
7. Click the **Approve** button and click **OK** on the confirmation dialog.
8. Click the **Done** button and click **OK** on the confirmation dialog.
9. Click the **Generate Teaching Assignment** button.
10. In the wizard that appears, fill in the fields:
    - **Academic Term** _(required)_: Select the term the teaching assignments are made
      for.
11. Click **Generate**.

## Post-Condition

- After step 3 the **Teaching** tab has one line per sub subject of the curriculum line,
  with its **Sub Subject** and its share of the weekly hours. A curriculum line without
  sub subjects still gets one line per subject and grade.
- A sub subject that gets no weekly hours from the split has no line.
- After step 11 the **Result** report of the wizard lists the teaching assignments made.
  Each teacher gets a **Draft** assignment whose **Main** line carries the sub subject
  of the plan line.
- On a **Subject Class Group** line, the surplus of groups is reported per sub subject.
- Running the generation again adds nothing for the lines already present.
