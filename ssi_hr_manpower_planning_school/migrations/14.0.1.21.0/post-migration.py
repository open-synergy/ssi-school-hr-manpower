# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.20.1 -> 14.0.1.21.0
#
# Changes: the single curriculum of a manpower planning becomes several
#          curriculums, one per grade. The curriculum of every planning is
#          copied from the old column into the new relation table.

from openupgradelib import openupgrade


@openupgrade.migrate()
def migrate(env, version):
    """Copy the curriculum of every planning into ``curriculum_ids``.

    The old column is still present at this point, because Odoo removes
    the field only after all modules are loaded. A database that never
    had the column is left as it is.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; the number of copied rows is logged
    """
    if not openupgrade.column_exists(env.cr, "manpower_planning", "curriculum_id"):
        return
    openupgrade.logged_query(
        env.cr,
        """
        INSERT INTO manpower_planning_school_curriculum_rel
            (planning_id, curriculum_id)
        SELECT id, curriculum_id
        FROM manpower_planning
        WHERE curriculum_id IS NOT NULL
        ON CONFLICT DO NOTHING
        """,
    )
    env["manpower_planning"].invalidate_cache(["curriculum_ids"])
