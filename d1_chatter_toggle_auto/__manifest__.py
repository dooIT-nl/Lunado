{
    "name": "Chatter Toggle",
    "summary": "Hide or show the chatter per model from the form view's gear menu (preference remembered per browser)",
    "version": "20.0.1.1.0",
    "category": "Productivity/Discuss",
    "author": "dooIT B.V.",
    "website": "https://dooit.nl",
    "license": "LGPL-3",
    "depends": ["mail"],
    "data": [],
    "assets": {
        "web.assets_backend": [
            "d1_chatter_toggle_auto/static/src/js/chatter_toggle_service.js",
            "d1_chatter_toggle_auto/static/src/js/form_renderer_patch.js",
            "d1_chatter_toggle_auto/static/src/js/chatter_toggle_cog_item.js",
            "d1_chatter_toggle_auto/static/src/xml/chatter_toggle_cog_item.xml",
        ],
        "web.assets_tests": [
            "d1_chatter_toggle_auto/static/tests/tours/**/*",
        ],
    },
    "installable": True,
    "application": False,
    "description": """
        Chatter Toggle 20.0.1.1.0
        =========================
        * 20.0 (v1.1.0): rewritten for Odoo 20 as an OWL patch instead of
          DOM manipulation. The toggle is a 'Hide chatter' / 'Show chatter'
          item in the form view's gear (actions) menu; the hidden state
          is applied through the mail form renderer's layout logic
          (mailLayout), so the form simply takes the full width. The
          preference is still stored per model in the browser
          (localStorage key chatter_hidden_<model>, unchanged), so
          existing preferences keep working. Manifest brought up to the
          dooIT guidelines (summary, category, author, changelog); the
          module now depends on mail (it patches the mail chatter layout).
          Verified by a browser tour test.
        * v1.0: initial release — floating toggle button injected in the
          control panel with a MutationObserver and CSS to hide the chatter.
    """,
}
