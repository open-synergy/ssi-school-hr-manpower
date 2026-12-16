# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.11.0 -> 14.0.1.12.0
#
# Changes: the school field "Picket Hours per Day" is removed. The
#          picket hours of the workload now come from the final hours of
#          the picket lines counted per week. Odoo drops the field
#          record but keeps the column, so the column is dropped here.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)


@openupgrade.migrate()
def migrate(env, version):
    """Drop the column of the removed picket hours per day field.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; drops the column of the school table when it exists
    """
    column = "manpower_picket_weekly_hours_per_day"
    if openupgrade.column_exists(env.cr, "school", column):
        openupgrade.drop_columns(env.cr, [("school", column)])
        _logger.info("Dropped school.%s.", column)
    else:
        _logger.info("Column school.%s is absent, nothing to drop.", column)
