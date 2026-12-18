"""Odoo 20: de leveranciers-incoterm is een standaardveld geworden
(res.partner.purchase_incoterm_id). Neem de waarden van het vervallen
d1_incoterm_id over (bestaande standaardwaarden winnen) en ruim het veld op.

Draait alleen op databases waar de module al op 19 geinstalleerd was
(staging/dev); op een verse installatie en op productie (hook) is er geen
d1_incoterm_id-kolom.
"""
import logging

from odoo.upgrade import util

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Kopieer d1_incoterm_id naar purchase_incoterm_id en verwijder het
    oude veld."""
    if not util.column_exists(cr, "res_partner", "d1_incoterm_id"):
        return
    if not util.column_exists(cr, "res_partner", "purchase_incoterm_id"):
        # kolom van het standaardveld wordt pas door de purchase-update
        # aangemaakt; op zo'n database is er niets te migreren
        util.create_column(cr, "res_partner", "purchase_incoterm_id", "int4")
    cr.execute(
        "UPDATE res_partner SET purchase_incoterm_id = d1_incoterm_id "
        "WHERE d1_incoterm_id IS NOT NULL AND purchase_incoterm_id IS NULL"
    )
    _logger.info(
        "d1_purchase_partner_delivery: moved %s vendor incoterm(s) to the "
        "standard field purchase_incoterm_id", cr.rowcount,
    )
    util.remove_field(cr, "res.partner", "d1_incoterm_id")
