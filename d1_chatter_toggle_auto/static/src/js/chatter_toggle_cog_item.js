import { Component } from "@odoo/owl";

import { DropdownItem } from "@web/core/dropdown/dropdown_item";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useBus, useService } from "@web/core/utils/hooks";
import { render } from "@web/owl2/utils";

/**
 * "Hide chatter" / "Show chatter" item in the gear (actions) menu of form
 * views whose architecture contains a <chatter/> element.
 */
export class D1ChatterToggleCogItem extends Component {
    static template = "d1_chatter_toggle_auto.CogItem";
    static components = { DropdownItem };

    setup() {
        this.chatterToggle = useService("d1_chatter_toggle");
        useBus(this.chatterToggle.bus, "D1_CHATTER_TOGGLE", () => render(this));
    }

    get resModel() {
        return this.env.model.root.resModel;
    }

    get isHidden() {
        return this.chatterToggle.isHidden(this.resModel);
    }

    get label() {
        return this.isHidden ? _t("Show chatter") : _t("Hide chatter");
    }

    onSelected() {
        this.chatterToggle.toggle(this.resModel);
    }
}

registry.category("cogMenu").add(
    "d1_chatter_toggle",
    {
        Component: D1ChatterToggleCogItem,
        groupNumber: 30,
        isDisplayed: (env) =>
            env.config.viewType === "form" &&
            !!env.config.viewArch?.querySelector("chatter") &&
            !!env.model?.root?.resModel,
    },
    { sequence: 30 }
);
