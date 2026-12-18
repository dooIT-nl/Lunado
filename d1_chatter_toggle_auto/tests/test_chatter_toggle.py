from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install", "d1_chatter_toggle_auto")
class TestD1ChatterToggle(HttpCase):
    """Browser smoke test: the gear-menu item hides and shows the chatter."""

    def test_toggle_chatter_on_partner_form(self):
        """Verberg en toon de chatter op een contactformulier via het
        tandwielmenu; de tour controleert dat de chatter echt uit en weer in
        de gerenderde form verdwijnt/verschijnt."""
        partner = self.env["res.partner"].create({"name": "D1 Chatter Test"})
        self.start_tour(
            f"/odoo/res.partner/{partner.id}",
            "d1_chatter_toggle_auto.toggle",
            login="admin",
        )
