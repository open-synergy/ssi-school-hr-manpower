// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_hr_manpower_planning_school.manpower_planning_sub_subject_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // One Flow step "Click the <button> and click OK" of a transition,
        // gated on the status it sets.
        function transition(label, button, status) {
            return [
                {
                    content: "Click the " + label + " button",
                    trigger: ".o_statusbar_buttons button[name='" + button + "']",
                    extra_trigger: "body:not(:has(.modal)) .o_form_view",
                },
                {
                    content: "Confirm the " + label + " dialog",
                    trigger: ".modal-footer button.btn-primary",
                    in_modal: true,
                },
                {
                    content: "Status after " + label,
                    trigger:
                        ".o_statusbar_status .o_arrow_button[data-value='" +
                        status +
                        "'].btn-primary",
                    extra_trigger: "body:not(:has(.modal))",
                    run: function () {
                        // Assertion only.
                    },
                },
            ];
        }

        // Fill the Teacher of the teaching line of one sub subject.
        function fillTeacher(subSubject, teacher, filled) {
            return [
                {
                    content: "Edit the line of " + subSubject,
                    trigger:
                        ".o_field_x2many[name='teaching_ids'] .o_data_row:contains(" +
                        subSubject +
                        ") .o_data_cell:first",
                    extra_trigger: ".o_form_view.o_form_editable",
                },
                {
                    content: "Fill in the Teacher of " + subSubject,
                    trigger:
                        ".o_selected_row .o_field_many2one[name='employee_id'] input",
                    run: "text " + teacher,
                },
                {
                    content: "Pick the Teacher from the dropdown",
                    trigger:
                        ".ui-autocomplete:visible .ui-menu-item a:contains(" +
                        teacher +
                        ")",
                    in_modal: false,
                },
                {
                    // The header answers the onchange of the line.
                    content: "Header counts the filled teaching line",
                    trigger:
                        ".o_form_view .o_field_widget[name='quantity_filled']:contains(" +
                        filled +
                        ")",
                    run: function () {
                        // Assertion only.
                    },
                },
            ];
        }

        // IK: docs/manpower_planning/30-generate-sub-subject-teaching.md
        tour.register(
            "ssi_hr_manpower_planning_school_sub_subject_manpower_planning_generate",
            {
                test: true,
                url: "/web",
            },
            [].concat(
                // Flow 1 -- Open the Human Resource > Manpower Planning >
                // Manpower Plannings menu.
                [
                    tour.stepUtils.showAppsMenuItem(),
                    {
                        content: "Open the Human Resource app",
                        trigger:
                            '.o_app[data-menu-xmlid="ssi_hr.menu_root_human_resource"]',
                    },
                    {
                        content: "Open the Manpower Planning menu",
                        trigger:
                            '.o_menu_sections [data-menu-xmlid="ssi_hr_manpower_planning.manpower_planning_menu"]',
                    },
                    {
                        content: "Open the Manpower Plannings menu",
                        trigger:
                            '.o_menu_sections [data-menu-xmlid="ssi_hr_manpower_planning.manpower_planning_menu_item"]',
                    },
                    {
                        content: "Manpower Plannings list is displayed",
                        trigger:
                            ".o_control_panel .breadcrumb-item.active:contains(Manpower Plannings)",
                        extra_trigger: ".o_list_view",
                        run: function () {
                            // Assertion only.
                        },
                    },

                    // Flow 2 -- Open the draft planning.
                    {
                        content: "Open the manpower planning",
                        trigger:
                            ".o_data_row:contains(Tour SSS Dept) .o_data_cell:first",
                        extra_trigger: ".o_list_view",
                    },

                    // Flow 3 -- Click the Generate from Curriculum button.
                    {
                        content: "Click the Generate from Curriculum button",
                        trigger:
                            ".o_statusbar_buttons button[name='action_generate_teaching_from_curriculum']",
                        extra_trigger: ".o_form_view",
                    },
                    {
                        content: "Open the Teaching tab",
                        trigger: ".o_notebook .nav-link:contains(Teaching)",
                        extra_trigger: "body:not(:has(.modal)) .o_form_view",
                    },
                    {
                        content: "A line exists for the sub subject Conversation",
                        trigger:
                            ".o_field_x2many[name='teaching_ids'] .o_data_row:contains(Tour SSS Conversation)",
                        run: function () {
                            // Assertion only.
                        },
                    },
                    {
                        content: "A line exists for the sub subject Grammar",
                        trigger:
                            ".o_field_x2many[name='teaching_ids'] .o_data_row:contains(Tour SSS Grammar)",
                        run: function () {
                            // Assertion only.
                        },
                    },

                    // Flow 4 -- Edit and fill in the Teacher of each line.
                    {
                        content: "Click Edit",
                        trigger: ".o_form_button_edit",
                    },
                    {
                        content: "Open the Teaching tab in edit mode",
                        trigger: ".o_notebook .nav-link:contains(Teaching)",
                        extra_trigger: ".o_form_view.o_form_editable",
                    },
                ],
                fillTeacher("Tour SSS Conversation", "Tour SSS Teacher One", 1),
                fillTeacher("Tour SSS Grammar", "Tour SSS Teacher Two", 2),
                [
                    // Flow 5 -- Click Save.
                    {
                        content: "Click Save",
                        trigger: ".o_form_button_save",
                    },
                    {
                        content: "The planning is saved",
                        trigger: ".o_form_view.o_form_readonly",
                        run: function () {
                            // Assertion only.
                        },
                    },
                ],
                // Flow 6, 7 and 8 -- Confirm, Approve and Done.
                transition("Confirm", "action_confirm", "confirm"),
                transition("Approve", "action_approve_approval", "open"),
                transition("Done", "action_done", "done"),
                [
                    // Flow 9 -- Click the Generate Teaching Assignment button.
                    {
                        content: "Click the Generate Teaching Assignment button",
                        trigger:
                            ".o_statusbar_buttons button[name='action_generate_teaching_assignment']",
                        extra_trigger: "body:not(:has(.modal)) .o_form_view",
                    },

                    // Flow 10 -- Select the Academic Term. In 14.0 an in-modal
                    // trigger must not be prefixed with ".modal".
                    {
                        content: "Fill in the Academic Term",
                        trigger: ".o_field_many2one[name='academic_term_id'] input",
                        run: "text Tour SSS Term",
                    },
                    {
                        content: "Pick the Academic Term from the dropdown",
                        trigger:
                            ".ui-autocomplete:visible .ui-menu-item a:contains(Tour SSS Term)",
                        in_modal: false,
                    },

                    // Flow 11 -- Click Generate.
                    {
                        content: "Click Generate",
                        trigger: ".modal-footer button[name='action_confirm']",
                    },

                    // Post-Condition -- the report names both teachers.
                    {
                        content: "The result report names the first teacher",
                        trigger:
                            ".o_field_widget[name='result_summary']:contains(Tour SSS Teacher One)",
                        run: function () {
                            // Assertion only.
                        },
                    },
                    {
                        content: "The result report names the second teacher",
                        trigger:
                            ".o_field_widget[name='result_summary']:contains(Tour SSS Teacher Two)",
                        run: function () {
                            // Assertion only.
                        },
                    },
                ]
            )
        );
    }
);
