"""Post-init hook: datamigratie + eindschoonmaak van de Studio-conversie.

Naast het bekende patroon (datakopie, automation-/veldopschoning) doet dit
sluitstuk-cluster de laatste veeg:
* KvK-nummer (x_studio_coc) migreert naar de standaard-identifiers
  (Odoo 20: additional_identifiers['NL_KVK'], terugval 'OTHER'; op Odoo 19
  nog company_registry — besluit 17-09-2026);
* de Studio-automation 'Verkoop: Voeg Handling toe', het Handling-menu en
  de handmatige Handling-modellen (x_handling, x_handling_line_b0f2a)
  worden verwijderd (functioneel vervangen door d1_handling_cost);
* alle resterende studio_customization-views worden GEDEACTIVEERD (niet
  verwijderd) zodat de consultant ze op staging kan nalopen en eventueel
  gewenste lay-out alsnog als module-view kan (laten) porten.
"""
import logging

from lxml import etree

_logger = logging.getLogger(__name__)

MODULE = "d1_product_partner_data"

COLUMN_COPIES = [
    ("product_template", "x_studio_abc_code", "d1_abc_code",
     "x_studio_abc_code"),
    ("product_template", "x_studio_courant", "d1_courant",
     "x_studio_courant"),
    ("product_template", "x_studio_kostprijs_calc", "d1_cost_calc",
     "x_studio_kostprijs_calc"),
    ("sale_order", "x_studio_url_pakbon", "d1_delivery_note_url",
     "x_studio_url_pakbon"),
    # KvK-nummer: zie _migrate_coc_to_identifiers (Odoo 20 kent geen
    # company_registry meer)
]

REPLACED_AUTOMATIONS = [
    # functioneel vervangen door d1_handling_cost
    ("sale.order", "Verkoop: Voeg Handling toe"),
]

REPLACED_FIELDS = [
    ("product.template", "x_studio_abc_code"),
    ("product.template", "x_studio_courant"),
    ("product.template", "x_studio_available"),
    ("product.template", "x_studio_aantal_verpakkingen"),
    ("product.template", "x_studio_kostprijs_calc"),
    ("sale.order", "x_studio_url_pakbon"),
    ("res.partner", "x_studio_coc"),
    # data al gemigreerd door d1_handling_cost; veld zelf opruimen hoort hier
    ("res.partner", "x_studio_handling"),
]


def _column_exists(cr, table, column):
    """Controleer of een kolom bestaat (Studio-kolommen bestaan alleen op de
    productiedatabase)."""
    cr.execute(
        "SELECT 1 FROM information_schema.columns "
        "WHERE table_name = %s AND column_name = %s",
        (table, column),
    )
    return bool(cr.fetchone())


def _copy_columns(env):
    """Kopieer data van de x_studio-kolommen naar de doelkolommen."""
    for table, src, dest, expr in COLUMN_COPIES:
        if not _column_exists(env.cr, table, src):
            _logger.info("%s: %s.%s not present, skipping", MODULE, table, src)
            continue
        if not _column_exists(env.cr, table, dest):
            _logger.warning("%s: target %s.%s not present, skipping",
                            MODULE, table, dest)
            continue
        # Alleen kolomnamen/expressies uit de vaste lijst hierboven.
        env.cr.execute(
            "UPDATE {table} SET {dest} = {expr} "
            "WHERE {src} IS NOT NULL AND ({dest} IS NULL "
            "OR {dest}::text = '')".format(
                table=table, dest=dest, expr=expr, src=src
            )
        )
        _logger.info("%s: copied %s.%s -> %s (%s rows)",
                     MODULE, table, src, dest, env.cr.rowcount)


def _migrate_coc_to_identifiers(env):
    """Migreer het KvK-nummer (x_studio_coc) naar de standaard-identifiers.

    Odoo 20 heeft het veld company_registry vervangen door het JSON-veld
    additional_identifiers met een sleutel per identificatietype. Een
    geldig KvK-nummer (8 cijfers) gaat naar ``NL_KVK``; andere waarden
    (bv. buitenlandse registratienummers) naar de generieke sleutel
    ``OTHER`` ('Company ID'). Bestaande identifiers worden niet
    overschreven. Op een Odoo 19-database (kolom company_registry nog
    aanwezig) blijft de oorspronkelijke kolomkopie gelden.
    """
    cr = env.cr
    if not _column_exists(cr, "res_partner", "x_studio_coc"):
        _logger.info("%s: res_partner.x_studio_coc not present, skipping",
                     MODULE)
        return
    if _column_exists(cr, "res_partner", "company_registry"):
        # Odoo 19: standaardveld company_registry (besluit 17-09-2026)
        cr.execute(
            "UPDATE res_partner SET company_registry = x_studio_coc "
            "WHERE x_studio_coc IS NOT NULL AND (company_registry IS NULL "
            "OR company_registry = '')"
        )
        _logger.info("%s: copied res_partner.x_studio_coc -> "
                     "company_registry (%s rows)", MODULE, cr.rowcount)
        return
    if "additional_identifiers" not in env["res.partner"]._fields:
        _logger.warning("%s: neither company_registry nor "
                        "additional_identifiers available; KvK numbers "
                        "(x_studio_coc) were not migrated", MODULE)
        return
    cr.execute(
        "SELECT id, x_studio_coc FROM res_partner "
        "WHERE x_studio_coc IS NOT NULL AND btrim(x_studio_coc) <> ''"
    )
    Partner = env["res.partner"]
    migrated, skipped, failed = 0, 0, 0
    for partner_id, coc in cr.fetchall():
        partner = Partner.browse(partner_id)
        identifiers = dict(partner.additional_identifiers or {})
        if identifiers.get("NL_KVK") or identifiers.get("OTHER"):
            skipped += 1
            continue
        value = coc.strip()
        key = (
            "NL_KVK"
            if Partner._validate_identifier("NL_KVK", value)["valid"]
            else "OTHER"
        )
        identifiers[key] = value
        try:
            with cr.savepoint():
                partner.write({"additional_identifiers": identifiers})
            migrated += 1
        except Exception as exc:
            failed += 1
            _logger.warning(
                "%s: could not migrate KvK %r of partner %s (%s)",
                MODULE, value, partner_id, exc)
    _logger.info(
        "%s: migrated %s KvK number(s) to additional_identifiers "
        "(%s already set, %s failed)", MODULE, migrated, skipped, failed)


def _remove_replaced_automations(env):
    """Verwijder de vervangen Studio-automations inclusief server-acties."""
    if "base.automation" not in env:
        # base_automation is niet geinstalleerd (verse database zonder
        # Studio): er valt niets op te ruimen.
        _logger.info("%s: base.automation not available, skipping "
                     "automation cleanup", MODULE)
        return
    for model_name, name in REPLACED_AUTOMATIONS:
        autos = env["base.automation"].search(
            [
                ("model_id.model", "=", model_name),
                ("name", "=", name),
                "|", ("active", "=", True), ("active", "=", False),
            ]
        )
        if not autos:
            continue
        actions = autos.action_server_ids
        autos.unlink()
        try:
            actions.unlink()
        except Exception:
            _logger.warning("%s: could not remove server action(s) %s",
                            MODULE, actions.mapped("name"), exc_info=True)
        _logger.info("%s: removed automation '%s' (%s)", MODULE, name,
                     model_name)


def _strip_field_from_studio_views(env, model_name, field_name):
    """Verwijder veld-verwijzingen uit Studio-views zodat die geldig blijven
    nadat het veld is verwijderd. Blijft het veld ergens in attributen of
    xpath-expressies staan (niet schoon te knippen), dan wordt de hele
    Studio-view gedeactiveerd."""
    # BEWUST geen modelfilter: regelvelden staan embedded in views van het
    # oudermodel (orderregels in de sale.order-form, moves in de
    # stock.picking-form) — Odoo's verwijdercheck valideert al die views.
    views = env["ir.ui.view"].search([("arch_db", "like", field_name)])
    for view in views:
        xml_id = view.get_external_id().get(view.id) or ""
        if not xml_id.startswith("studio_customization."):
            continue
        try:
            arch = etree.fromstring(view.arch_db.encode("utf-8"))
            nodes = arch.xpath(
                "//field[@name='%s'] | //label[@for='%s'] "
                "| //xpath[contains(@expr, '%s')]"
                % (field_name, field_name, field_name)
            )
            for node in nodes:
                node.getparent().remove(node)
            new_arch = etree.tostring(arch, encoding="unicode")
            if field_name in new_arch:
                view.active = False
                _logger.info(
                    "%s: view %s still references %s in attributes; "
                    "deactivated the view", MODULE, xml_id, field_name)
            elif nodes:
                view.arch_db = new_arch
                _logger.info("%s: stripped %s from view %s",
                             MODULE, field_name, xml_id)
        except Exception:
            _logger.warning(
                "%s: could not strip %s from view %s; deactivating view",
                MODULE, field_name, xml_id, exc_info=True)
            view.active = False


def _remove_replaced_fields(env):
    """Verwijder de vervangen handmatige Studio-velden (na de datakopie).

    Meerdere passes: afhankelijkheidsketens (bv. een related veld op
    stock.move dat naar de orderregel wijst) blokkeren de eerste poging maar
    lossen op zodra de afhankelijke velden weg zijn. Definitief mislukte
    velden worden zonder traceback gelogd (schoon buildlog) en kunnen
    handmatig worden opgeruimd; de installatie blokkeert nooit.
    """
    remaining = list(REPLACED_FIELDS)
    failures = []
    for _pass in range(4):
        failures = []
        for model_name, field_name in remaining:
            field = env["ir.model.fields"].search(
                [
                    ("model", "=", model_name),
                    ("name", "=", field_name),
                    ("state", "=", "manual"),
                ]
            )
            if not field:
                continue
            _strip_field_from_studio_views(env, model_name, field_name)
            try:
                field.unlink()
                _logger.info("%s: removed studio field %s.%s",
                             MODULE, model_name, field_name)
            except Exception as exc:
                failures.append((model_name, field_name, str(exc)))
        if not failures:
            return
        remaining = [(m, f) for m, f, _ in failures]
    for model_name, field_name, reason in failures:
        _logger.warning(
            "%s: could not remove studio field %s.%s after multiple passes "
            "(%s); please clean up manually",
            MODULE, model_name, field_name, reason)


def _remove_stale_studio_field_rows(env):
    """Verwijder wees-metadata van x_studio-velden: ir.model.fields-rijen
    zonder bijbehorend veld in het register.

    Achtergrond: product.product en res.users erven via _inherits van
    product.template en res.partner. Voor elk Studio-veld op het oudermodel
    maakt Odoo automatisch een gedelegeerd veld (state 'base') op het
    kindmodel aan. Bij het verwijderen van het handmatige ouderveld verdwijnt
    de delegatie uit het register, maar de metadata-rij blijft staan:
    'base'-rijen worden alleen opgeruimd bij een update van de eigenaar-module
    en die is er voor deze rijen niet. Ze zijn via de UI niet te verwijderen
    (basisveld) en vervuilen de veldenlijst en toekomstige upgrades.

    Criterium — bewust NIET via het register (tijdens het laden/migreren is
    het register nog niet compleet; modules die later laden, zoals
    d1_studio_compat, lijken dan ten onrechte afwezig): een gedelegeerde rij
    op het kindmodel is wees zodra er geen veldrij met dezelfde naam meer op
    het oudermodel bestaat. Dat is puur in de database te bepalen en dus
    onafhankelijk van de laadvolgorde.

    Veiligheidsregels:
    * alleen de _inherits-kindmodellen (product.product, res.users) worden
      geveegd; velden op andere modellen blijven ongemoeid (aliassen van
      d1_studio_compat leven op de oudermodellen en hun delegaties op de
      kindmodellen hebben een ouderrij — beide blijven staan);
    * alleen state 'base' (delegaties); handmatige velden lopen via
      _remove_replaced_fields;
    * velden van de handmatige x_handling-modellen verdwijnen samen met het
      model (zie _remove_handling_models) en blijven hier buiten schot.
    """
    # SQL i.p.v. ORM: ir.model.fields.unlink() weigert 'base'-rijen, en er
    # valt hier niets anders op te ruimen dan de metadata zelf (geen kolom,
    # geen registerveld). Geen gebruikersinvoer in de query.
    delegations = [
        ("product.product", "product.template"),
        ("res.users", "res.partner"),
    ]
    removed = []
    for child, parent in delegations:
        env.cr.execute(
            r"SELECT f.id, f.name FROM ir_model_fields f "
            r"WHERE f.model = %s AND f.name LIKE 'x\_studio\_%%' "
            r"AND f.state = 'base' "
            r"AND NOT EXISTS (SELECT 1 FROM ir_model_fields p "
            r"                WHERE p.model = %s AND p.name = f.name) "
            r"ORDER BY f.name",
            (child, parent),
        )
        for field_id, field_name in env.cr.fetchall():
            try:
                with env.cr.savepoint():
                    env.cr.execute(
                        "DELETE FROM ir_model_data "
                        "WHERE model = 'ir.model.fields' AND res_id = %s",
                        (field_id,))
                    env.cr.execute(
                        "DELETE FROM ir_model_fields WHERE id = %s",
                        (field_id,))
                removed.append("%s.%s" % (child, field_name))
            except Exception as exc:
                _logger.warning(
                    "%s: could not remove stale field row %s.%s (%s); "
                    "please clean up manually",
                    MODULE, child, field_name, exc)
    if removed:
        env["ir.model.fields"].invalidate_model()
        env.transaction.invalidate_ormcache()
        _logger.info("%s: removed %s stale x_studio field row(s): %s",
                     MODULE, len(removed), ", ".join(removed))


def _remove_handling_menu(env):
    """Verwijder het Studio-menu en de vensteractie van Handling (vervangen
    door d1_handling_cost)."""
    imds = env["ir.model.data"].search(
        [
            ("module", "=", "studio_customization"),
            ("model", "in", ("ir.ui.menu", "ir.actions.act_window")),
        ]
    )
    # eerst verzamelen: unlink van het doelrecord verwijdert (cascade) ook
    # het ir.model.data-record zelf
    targets = [(imd.model, imd.res_id) for imd in imds]
    for model_name, res_id in targets:
        record = env[model_name].browse(res_id).exists()
        if not record:
            continue
        try:
            name = record.display_name
            record.unlink()
            _logger.info("%s: removed studio %s '%s'", MODULE, model_name,
                         name)
        except Exception:
            _logger.warning("%s: could not remove studio %s (id %s)",
                            MODULE, model_name, res_id, exc_info=True)


# handmatige Studio-modellen van de oude Handling-matrix (vervangen door
# d1_handling_cost); de regels eerst — die verwijzen met een m2o naar
# x_handling
HANDLING_MODELS = ("x_handling_line_b0f2a", "x_handling")


def _remove_handling_models(env, model_names=HANDLING_MODELS):
    """Verwijder de handmatige Studio-modellen van de oude Handling-matrix.

    De data is al gemigreerd door d1_handling_cost; het menu en de automation
    zijn eerder in deze hook opgeruimd. Views op de modellen gaan eerst; de
    modellen zelf worden in EEN unlink verwijderd met de uninstall-vlag
    (_force_unlink). Daarmee laat Odoo's eigen cascade de interne
    afhankelijkheden toe (het related-veld x_currency_id op x_handling_id,
    het monetary-veld dat op x_currency_id hangt) en neemt het ook velden op
    andere modellen die naar deze modellen verwijzen en hun delegaties mee —
    hetzelfde mechanisme als bij het deinstalleren van studio_customization.
    Bewust en beperkt tot deze twee vervangen matrix-modellen (bevinding
    go-live-rehearsal 25-09-2026: losse veldverwijdering blokkeerde en liet
    het register vervuild achter, waarna de view-deactivatie de installatie
    liet afbreken op 'Field x_active does not exist').

    Besluit 25-09-2026: de handmatige verwijderstap na verificatie
    (deploy-checklist stap 9) vervalt hiermee.
    """
    from odoo.addons.base.models.ir_model import MODULE_UNINSTALL_FLAG

    models = env["ir.model"].search(
        [("model", "in", list(model_names)), ("state", "=", "manual")]
    )
    if not models:
        return
    names = models.mapped("model")
    try:
        with env.cr.savepoint():
            views = env["ir.ui.view"].with_context(
                active_test=False
            ).search([("model", "in", names)])
            view_count = len(views)
            views.unlink()
            # aantal datarijen loggen vóór de tabellen (cascade) verdwijnen;
            # tabelnamen komen uit de vaste lijst hierboven
            row_counts = []
            for name in names:
                env.cr.execute(
                    'SELECT COUNT(*) FROM "%s"' % name.replace(".", "_"))
                row_counts.append("%s: %s" % (name, env.cr.fetchone()[0]))
            models.with_context(**{MODULE_UNINSTALL_FLAG: True}).unlink()
        # de uninstall-vlag slaat de registry-herlaad over (die doet normaal
        # de module-loader); hier zelf doen zodat views hierna tegen een
        # kloppend register valideren
        env.flush_all()
        env.registry._setup_models__(env.cr)
        _logger.info(
            "%s: removed studio models %s (%s view(s); data rows %s)",
            MODULE, ", ".join(names), view_count, "; ".join(row_counts),
        )
    except Exception as exc:
        # register kan velden kwijt zijn die de rollback in de database wél
        # terugzette — herladen, anders breekt een latere view-validatie
        env.invalidate_all()
        try:
            env.registry._setup_models__(env.cr)
        except Exception:
            _logger.warning("%s: could not reload registry", MODULE,
                            exc_info=True)
        _logger.warning(
            "%s: could not remove studio models %s (%s); "
            "please clean up manually", MODULE, ", ".join(names), exc,
        )


def _deactivate_remaining_studio_views(env):
    """Deactiveer alle resterende studio_customization-views (eindschoonmaak;
    bewust niet verwijderen zodat gewenste lay-out op staging nog te
    beoordelen is)."""
    imds = env["ir.model.data"].search(
        [
            ("module", "=", "studio_customization"),
            ("model", "=", "ir.ui.view"),
        ]
    )
    views = env["ir.ui.view"].browse(imds.mapped("res_id")).exists()
    deactivated = []
    for view in views.filtered("active"):
        # per view een savepoint: de write valideert de arch, en één
        # niet-valideerbare view mag de installatie nooit afbreken
        # (bevinding go-live-rehearsal 25-09-2026)
        try:
            with env.cr.savepoint():
                view.active = False
            deactivated.append(view.name)
        except Exception as exc:
            _logger.warning(
                "%s: could not deactivate studio view %s (%s); "
                "please review manually", MODULE, view.name, exc,
            )
    if deactivated:
        _logger.info(
            "%s: deactivated %s remaining studio views: %s",
            MODULE, len(deactivated), deactivated,
        )


def post_init_hook(env):
    """Migreer Studio-data en voer de eindschoonmaak van de conversie uit."""
    _copy_columns(env)
    _migrate_coc_to_identifiers(env)
    _remove_replaced_automations(env)
    _remove_replaced_fields(env)
    _remove_stale_studio_field_rows(env)
    _remove_handling_menu(env)
    _remove_handling_models(env)
    _deactivate_remaining_studio_views(env)
