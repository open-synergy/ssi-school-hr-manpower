// Copyright 2026 OpenSynergy Indonesia
// Copyright 2026 PT. Simetri Sinergi Indonesia
// License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

odoo.define(
    "ssi_hr_manpower_planning_school_talent_development.manpower_planning_tour",
    function (require) {
        "use strict";

        var tour = require("web_tour.tour");

        // IK: docs/manpower_planning/22-import-talent-development.md
        tour.register(
            "ssi_hr_manpower_planning_school_talent_development_manpower_planning_import_talent_development",
            {
                test: true,
                url: "/web",
            },
            [
                // Flow 1 -- Open the Manpower Plannings menu.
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
                    // Gate on the TARGET action, not on "some list view".
                    content: "Manpower Plannings list is displayed",
                    trigger:
                        ".o_control_panel .breadcrumb-item.active:contains(Manpower Plannings)",
                    extra_trigger: ".o_list_view",
                    run: function () {
                        // Assertion only; do not trigger the default click action.
                    },
                },

                // Flow 2 -- Open the draft planning to fill.
                {
                    content: "Open the manpower planning",
                    trigger: ".o_data_row:contains(Tour MPPT Dept) .o_data_cell:first",
                    extra_trigger: ".o_list_view",
                },
                {
                    content: "Form is open",
                    trigger: ".o_form_view",
                    run: function () {
                        // Assertion only.
                    },
                },

                // Flow 3 -- Click the Import Talent Development Coaches button.
                {
                    content: "Click the Import Talent Development Coaches button",
                    trigger:
                        ".o_statusbar_buttons button[name='action_import_talent_development']",
                    extra_trigger: ".o_form_view",
                },

                // Post-Condition -- the Additional Assignments tab lists the
                // imported line with the type and the employee.
                {
                    content: "Open the Additional Assignments tab",
                    trigger: ".o_notebook .nav-link:contains(Additional Assignments)",
                    extra_trigger: "body:not(:has(.modal)) .o_form_view",
                },
                {
                    content: "The imported coach line is listed",
                    trigger:
                        ".o_field_x2many[name='assignment_ids'] .o_data_row:contains(Tour MPPT Coach Type)",
                    run: function () {
                        // Assertion only.
                    },
                },
                {
                    content: "The line has the trainer as employee",
                    trigger:
                        ".o_field_x2many[name='assignment_ids'] .o_data_row:contains(Tour MPPT Coach Type):contains(Tour MPPT Trainer)",
                    run: function () {
                        // Assertion only.
                    },
                },
            ]
        );
    }
);
