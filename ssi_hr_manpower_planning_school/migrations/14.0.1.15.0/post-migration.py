# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
#
# Migration: 14.0.1.14.0 -> 14.0.1.15.0
#
# Changes: the wizard that imported teaching lines from the teaching
#          assignments (model import_teaching_assignment) is removed;
#          the planning now generates the teaching assignments instead.
#          Odoo does not delete the view, the access row, the model, the
#          fields and the table of a model that is gone from the code,
#          and the leftover rows make the next update raise a KeyError
#          on the missing model. This script purges every trace of the
#          wizard. Its data is disposable (wizard input, never state
#          worth keeping), and the teaching lines of the plannings and
#          their links to teaching assignment lines are not touched.

import logging

from openupgradelib import openupgrade

_logger = logging.getLogger(__name__)

OLD_MODEL = "import_teaching_assignment"
OLD_TABLE = "import_teaching_assignment"
OLD_XML_IDS = [
    # Dependents first: the access row, then the view.
    "ssi_hr_manpower_planning_school.import_teaching_assignment_user_access",
    "ssi_hr_manpower_planning_school.import_teaching_assignment_view_form",
]


@openupgrade.migrate()
def migrate(env, version):
    """Purge every leftover record and the table of the removed wizard.

    Removes, in dependency order, the access row and the view by their
    external ids, then the translations, the external ids, the fields
    and the model rows of ``import_teaching_assignment``, and drops its
    table. The wizard had no many2many relation table, because its
    allowed terms field is not stored, so there is nothing to drop
    before the table itself.

    Idempotent: every ``DELETE`` is scoped by the old model name and the
    ``DROP TABLE`` uses ``IF EXISTS``, so a second run changes nothing.

    :param env: the migration environment
    :param version: the version being migrated to (unused)
    :return: nothing; purges the removed wizard
    """
    cr = env.cr
    existing = [
        xml_id for xml_id in OLD_XML_IDS if env.ref(xml_id, raise_if_not_found=False)
    ]
    if existing:
        openupgrade.delete_records_safely_by_xml_id(env, existing)
    rows = openupgrade.logged_query(
        cr,
        "DELETE FROM ir_translation WHERE name LIKE %s",
        (OLD_MODEL + ",%",),
    )
    _logger.info("Deleted %s ir.translation row(s).", rows)
    rows = openupgrade.logged_query(
        cr,
        "DELETE FROM ir_model_data WHERE module = %s AND ("
        "name = %s OR name LIKE %s)",
        (
            "ssi_hr_manpower_planning_school",
            "model_" + OLD_MODEL,
            "field_" + OLD_MODEL + "\\_\\_%",
        ),
    )
    _logger.info("Deleted %s ir.model.data row(s).", rows)
    rows = openupgrade.logged_query(
        cr,
        "DELETE FROM ir_model_fields WHERE model = %s",
        (OLD_MODEL,),
    )
    _logger.info("Deleted %s ir.model.fields row(s).", rows)
    rows = openupgrade.logged_query(
        cr,
        "DELETE FROM ir_model WHERE model = %s",
        (OLD_MODEL,),
    )
    _logger.info("Deleted %s ir.model row(s).", rows)
    openupgrade.logged_query(cr, "DROP TABLE IF EXISTS %s" % OLD_TABLE)
