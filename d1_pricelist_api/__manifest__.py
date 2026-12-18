{
    "name": "Pricelist Price API",
    "summary": "Public JSON-2 API method to compute customer pricelist prices",
    "version": "20.0.1.1.0",
    "category": "Sales/Sales",
    "author": "dooIT B.V.",
    "website": "https://dooit.nl",
    "license": "LGPL-3",
    "depends": ["product"],
    "data": [],
    "installable": True,
    "application": False,
    "description": """
        Pricelist Price API 20.0.1.1.0
        ==============================
        * 20.0: converted to Odoo 20 — JSON-2 endpoint unchanged (now served
          by the standard 'rpc' module; API keys need the RPC scope); empty
          access CSV removed (ir.model.access no longer exists in Odoo 20).
        * v1.1: response now includes default_code (internal reference) so
          callers can verify the resolved product variant.
        * v1.0: initial release — public method d1_api_get_customer_price on
          product.pricelist, exposing the internal pricelist price computation
          (excl. VAT, tiered pricing supported) to external systems via the
          Odoo JSON-2 API (Odoo 19+).
    """,
}
