{
    "name": "Transport Costs",
    "summary": "Calculate transport costs for quotations and sales orders based on three transport classes (TK1/TK2/TK3)",
    "version": "20.0.1.13.0",
    "category": "Sales",
    "author": "dooIT B.V.",
    "website": "https://dooit.nl",
    "license": "LGPL-3",
    "depends": ["sale_management", "delivery", "product"],
    "data": [
        "security/ir.access.csv",
        "data/shipping_class_data.xml",
        "data/length_bracket_data.xml",
        "data/transport_rate_data.xml",
        "wizard/res_config_settings_views.xml",
        "views/product_template_views.xml",
        "views/shipping_class_views.xml",
        "views/length_bracket_views.xml",
        "views/transport_rate_views.xml",
        "views/sale_order_views.xml",
        "views/menu.xml",
    ],
    "installable": True,
    "application": False,
    "description": """
        Transport Costs 20.0.1.13.0
        ===========================
        * 20.0: converted to Odoo 20 — version now carries the Odoo prefix (20.0.1.13.0); access rights moved to security/ir.access.csv; button icon fa-truck replaced by the Material Symbols icon local_shipping (Font Awesome was removed); ir.config_parameter get_param replaced by the typed get_float API (model and tests). No functional changes.
        * v1.13: groep 'Orderregel-berekening' op het Transport-tabblad heeft een technische naam gekregen, zodat andere modules er via XPath op kunnen aanhaken
        * v1.12: sneltoets Alt+B op de knop 'Bereken transportkosten' (data-hotkey)
        * v1.11: leveringswijze van de klant wordt bij het aanmaken van de offerte voorgevuld op de order (UI en API, stored precompute); de skip-route van v1.9 neemt de vaste leveringswijze nu ook echt over op de order; opzoeklogica geuniformeerd naar afleveradres met terugval op de commerciele partner (zoals de standaardwizard). Vervangt de kortstondige losse module d1_sale_partner_carrier. Opschoning: dood databestand data/product_data.xml verwijderd (stond nooit in de manifest; de code gebruikt het product van de carrier) en de transporttests gerepareerd die nog op dat product filterden — die waren op een verse database nooit groen.
        * v1.10: _sql_constraints omgezet naar models.Constraint (Odoo 19; oude syntax werd genegeerd waardoor de unieke-constraints niet actief waren)
        * v1.9: Skip transport calculation when customer has a fixed delivery method (partner property_delivery_carrier_id); note it in the chatter (i18n: en source + nl_NL)
        * v1.8: UoM-aware piece weight — use product_template.uom_id to detect length UoMs (m, cm, mm …) across TK1/TK2/TK3
        * v1.7: Fix TK1 piece weight for products sold by meter (weight/m × length = actual piece weight)
        * v1.6: Use carrier product for transport cost line, fix d1_length m→cm conversion in TK1
        * v1.5: i18n — d1_qty label 'Hoeveelheid', product_uom_qty label 'Aantal' (nl_NL)
        * v1.4: i18n — English source strings, Dutch (nl_NL) translations
        * v1.3: Carrier determination (TK1>TK3>TK2 priority), d1_length_cm → d1_length on order lines, d1_qty 0 decimals, d1_length 3 decimals, TK1 uses d1_qty
        * v1.2: Qty/Length fields on order lines + native calculation (replaces Studio automations)
        * v1.1: Weight banding per piece for TK1/TK2 (heavy/mid/light pools)
        * v1.0: Initial release — transport cost calculation for TK1/TK2/TK3
    """,
}
