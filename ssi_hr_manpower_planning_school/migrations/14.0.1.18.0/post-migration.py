# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.17.1 -> 14.0.1.18.0
#
# Changes: the import of the homeroom teachers is removed, and the
#          homeroom teachers are planned on their own table, one row per
#          class and term. The imported field "Homerooms" of the
#          additional assignment is removed, so its relation table is
#          dropped (Odoo only drops the relation table of manual
#          fields). The additional assignment lines of the homeroom
#          teacher type of the school of their planning, imported or
#          keyed in, are deleted; they are not converted. The stored
#          manpower figures of the plannings that lost lines are
#          recomputed.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)


@openupgrade.migrate()
def migrate(env, version):
    """Drop the homeroom relation table and the homeroom type lines.

    The relation table goes first, because it points to the assignment
    lines that are deleted next. Plannings without a school and schools
    without a homeroom teacher type are not touched.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; the number of deleted lines is logged
    """
    openupgrade.logged_query(
        env.cr,
        "DROP TABLE IF EXISTS manpower_planning_assignment_homeroom_rel",
    )
    openupgrade.logged_query(
        env.cr,
        """
        DELETE FROM manpower_planning_assignment a
        USING manpower_planning p, school s
        WHERE p.id = a.planning_id
            AND s.id = p.school_id
            AND a.type_id = s.manpower_homeroom_type_id
        RETURNING a.planning_id
        """,
    )
    planning_ids = list({row[0] for row in env.cr.fetchall()})
    _logger.info(
        "Deleted %s homeroom teacher assignment lines of %s plannings.",
        env.cr.rowcount,
        len(planning_ids),
    )
    # The deleted lines were counted by the stored manpower figures.
    # The raw DELETE left the cached assignment_ids of the plannings stale.
    env["manpower_planning"].invalidate_cache()
    plannings = env["manpower_planning"].browse(planning_ids)
    for name in ("quantity_needed", "quantity_filled", "quantity_vacant"):
        env.add_to_compute(plannings._fields[name], plannings)
    plannings.flush(["quantity_needed", "quantity_filled", "quantity_vacant"])
