import logging

from odoo import fields, models

_logger = logging.getLogger(__name__)


class ResPartner(models.Model):
    _inherit = "res.partner"

    # De standaard-incoterm per leverancier is sinds Odoo 20 een
    # standaardveld (purchase_incoterm_id, tabblad Inkoop); het vroegere
    # d1_incoterm_id is daarin opgegaan (migratie 20.0.1.1.0).
    d1_delivery_picking_type_id = fields.Many2one(
        comodel_name="stock.picking.type",
        string="Delivery Operation Type",
        help="Default operation type (Deliver To) for purchase orders of "
        "this vendor, unless the order's operation type is excluded "
        "(e.g. Dropship). The default incoterm is the standard field "
        "'Vendor Incoterm' on the Purchase tab.",
    )
