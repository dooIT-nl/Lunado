# d1_chatter_toggle_auto — Chatter Toggle

## Doel

Gebruikers kunnen de chatter per model verbergen zodat het formulier de
volledige breedte krijgt (bv. op verkooporders met veel regels). De keuze
wordt per browser onthouden (`localStorage`, sleutel `chatter_hidden_<model>`)
en geldt dus niet voor collega's.

## Gebruik

Open een formulier met chatter → tandwielmenu (acties) rechts van de titel →
**Chatter verbergen** / **Chatter tonen**.

## Werking (Odoo 20)

* `d1_chatter_toggle`-service: voorkeur per model + event-bus.
* Patch op `FormRenderer.mailLayout()` (mail): geeft `"NONE"` terug als de
  chatter voor dat model verborgen is, zodat de chatter niet gerenderd wordt
  en het formulier vanzelf de volledige breedte neemt. Geen CSS-hacks of
  DOM-manipulatie meer (de 1.0-versie werkte met een `MutationObserver`).
* Cog-menu-item (`cogMenu`-registry) dat alleen verschijnt op form-views met
  een `<chatter/>`-element.

## Bekende beperkingen

* De voorkeur staat in de browser, niet in de database (bewust: per
  gebruiker/apparaat, zonder serverronde).
* In dialoogvensters toont Odoo zelf geen chatter; daar is het item niet
  zichtbaar.

## Test

`odoo-bin --test-tags /d1_chatter_toggle_auto` draait een browser-tour
(`static/tests/tours/chatter_toggle_tour.js`) op een contactformulier.

## Contact

dooIT B.V. — https://dooit.nl
