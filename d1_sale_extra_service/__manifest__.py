{
    "name": "Sale Extra Service per Product Category",
    "summary": "Automatically add and sum an extra service line on sale orders based on the product category (replaces Studio automation)",
    "version": "20.0.1.0.3",
    "category": "Sales",
    "author": "dooIT B.V.",
    "website": "https://dooit.nl",
    "license": "LGPL-3",
    "depends": ["d1_shipping_cost"],
    "data": [
        "views/product_category_views.xml",
    ],
    "post_init_hook": "post_init_hook",
    "installable": True,
    "application": False,
    "description": """
        Sale Extra Service per Product Category 20.0.1.0.3
        ==================================================
        Cluster C4 van de Studio-conversie (zie docs/studio_conversie_plan.md).

        * 20.0: converted to Odoo 20 (no functional changes; order lines
          without a product — new in Odoo 20 — are skipped by the existing
          category check)
        * v1.0.3: post_init_hook slaat de automation-opschoning over als
          base_automation niet geinstalleerd is (fix: build faalde op een
          verse database zonder Studio)
        * v1.0.2: opschoning van de Studio-automation matcht nu op ilike
          (exacte naam bleek op staging net af te wijken)
        * v1.0.1: kolom Extra dienst op de categorielijst (view-pariteit)
        * v1.0: initiele versie — vervangt de Studio-automation
          'Verkooporderregel: Voeg dienst toe'. Veld hernoemd:
          product.category x_studio_extra_dienst ->
          d1_extra_service_product_id. De dienstregel wordt per
          dienst-artikel gesommeerd (verbetering: de Studio-versie telde
          regels van verschillende diensten bij elkaar op).
          Datamigratie en Studio-opschoning via post_init_hook.
    """,
}
