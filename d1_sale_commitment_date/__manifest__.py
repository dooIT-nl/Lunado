{
    "name": "Sale Commitment Date from Order Lines",
    "summary": "Compute the sale order delivery date from stock, incoming receipts and customer lead time",
    "version": "20.0.1.3.1",
    "category": "Sales",
    "author": "dooIT B.V.",
    "website": "https://dooit.nl",
    "license": "LGPL-3",
    "depends": ["sale_stock", "mrp"],
    "data": [
        "data/ir_config_parameter_data.xml",
        "views/res_partner_views.xml",
        "views/sale_order_views.xml",
    ],
    "installable": True,
    "application": False,
    "description": """
        Sale Commitment Date from Order Lines 20.0.1.3.1
        ================================================
        * 20.0: converted to Odoo 20 — ir.config_parameter get_param
          replaced by the typed get_bool/get_float API; BoM line unit field
          renamed (product_uom_id -> uom_id) in the kit/manufacture
          explosion; no functional changes
        * v1.3.1: cutoff-tijd als optionele lijstkolom met tijdnotatie
          (bevinding CIS20260925); migratie deactiveert de via Studio
          toegevoegde kolom zonder widget
        * v1.3: tijdelijke diagnose-chatternotitie die per regel uitlegt hoe
          de leverdatum is berekend; aan/uit via systeemparameter
          d1_sale_commitment_date.explain (geleverd op '1')
        * v1.2.1: standaardmelding 'Gevraagde datum is te snel' onderdrukt
          zolang de module de leverdatum berekent (expected_date telt
          sale_delay mee en spreekt de berekening onterecht tegen)
        * v1.2: klantbesluiten LUN verwerkt — voorraadbegrip = fysieke
          voorraad minus alle bevestigde uitgaande vraag; ontvangsten in het
          verleden afgetopt op vandaag; leverdatum afgerond op werkdagen met
          per-klant instelbare cutoff-tijd (default via systeemparameter)
        * v1.1: vertalingen toegevoegd (nl_NL, de_DE) voor velden, helpteksten
          en waarschuwingsbanner; bannertekst herschreven voor schone
          vertaaltermen
        * v1.0.1: velden met eigen label in de Delivery-sectie geplaatst
          (stonden labelloos in de Delivery Date-rij en waren onzichtbaar)
        * v1.0: initiele versie — berekening commitment_date per orderregel
          (vrije voorraad / eerstvolgende ontvangst / sale_delay), stuklijst-
          explosie voor kit- en productieartikelen, gewenste leverdatum klant
          met waarschuwingsbanner.
    """,
}
