{
    "name": "d1 Fix Studio Fields (deprecated)",
    "summary": "Stopgap for Studio computed fields — superseded by the Studio conversion modules; uninstall after deployment",
    "version": "20.0.1.0.2",
    "category": "Technical",
    "author": "dooIT B.V.",
    "website": "https://dooit.nl",
    "license": "LGPL-3",
    "depends": ["product"],
    "installable": True,
    "application": False,
    "description": """
        d1 Fix Studio Fields 20.0.1.0.2
        ===============================
        * 20.0 (v1.0.2): version bumped so the Odoo 20 upgrade of a database
          that still has this module installed (production) does not break;
          the module stays deprecated. Uninstall it right after the upgrade
          (before installing the conversion modules) and remove the folder
          once it is uninstalled everywhere.
        * v1.0.1: gemarkeerd als deprecated; license/summary toegevoegd.
          Deze module is vervangen door de Studio-conversie
          (d1_shipping_cost / d1_mrp_sawing). De map blijft in de repo
          totdat de module op ALLE databases (productie!) is gedeinstalleerd
          — een geinstalleerde module zonder code breekt de build.
          Deinstalleren via Apps na installatie van de conversie-modules;
          daarna mag de map definitief uit de repo.
        * v1.0: initiele versie (pleister voor Studio-computevelden).
    """,
}
