# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class SchoolHomeroom(models.Model):
    # Adds the link back to the homeroom teacher lines of the manpower
    # plannings that were applied to the homeroom.
    _inherit = "school_homeroom"

    manpower_planning_homeroom_ids = fields.One2many(
        string="Manpower Planning Lines",
        comodel_name="manpower_planning_homeroom",
        inverse_name="homeroom_id",
        readonly=True,
        help="Homeroom teacher lines of manpower plannings that were "
        "applied to this homeroom.",
    )
