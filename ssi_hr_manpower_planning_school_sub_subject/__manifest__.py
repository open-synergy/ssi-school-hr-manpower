# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
# pylint: disable=C8101
{
    "name": "HR - Manpower Planning - School - Sub Subject",
    "version": "14.0.1.0.1",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "license": "AGPL-3",
    "installable": True,
    "auto_install": True,
    "application": False,
    "depends": [
        "ssi_hr_manpower_planning_school",
        "ssi_school_academic_sub_subject",
        "web_tour",
    ],
    "data": [
        "views/manpower_planning.xml",
        "views/manpower_planning_teaching_realization.xml",
        "views/assets.xml",
    ],
    "demo": [],
}
