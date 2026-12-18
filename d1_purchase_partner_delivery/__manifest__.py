{
    "name": "Purchase Partner Delivery Defaults",
    "summary": "Default operation type from the vendor on purchase orders (replaces Studio automation; the vendor incoterm is standard since Odoo 20)",
    "version": "20.0.1.1.0",
    "category": "Purchases",
    "author": "dooIT B.V.",
    "website": "https://dooit.nl",
    "license": "LGPL-3",
    "depends": ["purchase_stock"],
    "data": [
        "views/res_partner_views.xml",
        "views/stock_picking_type_views.xml",
    ],
    "post_init_hook": "post_init_hook",
    "installable": True,
    "application": False,
    "description": """
        Purchase Partner Delivery Defaults 20.0.1.1.0
        =============================================
        Cluster C3 van de Studio-conversie (zie docs/studio_conversie_plan.md).

        * 20.0 (v1.1.0): converted to Odoo 20 — the vendor incoterm is now the
          standard field purchase_incoterm_id (Odoo 20 'Default Incoterm per
          vendor'); d1_incoterm_id is removed (pre-migration moves the values,
          the hook maps x_studio_incoterm_id to the standard field). Only the
          delivery operation type default remains custom. Behaviour change:
          an empty vendor incoterm no longer clears the order incoterm and
          the Dropship exclusion no longer applies to the incoterm.
        * v1.0.2: post_init_hook skips automation cleanup when base_automation
          is not installed (fix: build failed on a fresh database)
        * v1.0.1: optionele partnerlijst-kolom Type levering (view-pariteit)
        * v1.0: initiele versie — vervangt de Studio-automation 'Vul Leveren
          aan en Leverconditie'. Velden hernoemd:
          x_studio_type_levering -> d1_delivery_picking_type_id,
          x_studio_incoterm_id -> d1_incoterm_id.
          De hardcoded uitsluiting van operatietype id 10 (Dropship) is
          vervangen door een configureerbaar vinkje op het operatietype
          ('Geen leverdefaults van leverancier'); de migratie zet dit vinkje
          automatisch op het Dropship-type. Datamigratie en Studio-opschoning
          via post_init_hook.
    """,
}
