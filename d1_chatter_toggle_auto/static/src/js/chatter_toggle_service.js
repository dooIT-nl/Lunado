import { EventBus } from "@odoo/owl";

import { browser } from "@web/core/browser/browser";
import { registry } from "@web/core/registry";

/**
 * Per-model "chatter hidden" preference, kept in the browser's localStorage
 * (key `chatter_hidden_<model>`, same key as the 1.0 release so existing
 * preferences keep working). The bus notifies open form views of a toggle.
 */
export const d1ChatterToggleService = {
    start() {
        const bus = new EventBus();

        function storageKey(resModel) {
            return `chatter_hidden_${resModel}`;
        }

        function isHidden(resModel) {
            if (!resModel) {
                return false;
            }
            try {
                return browser.localStorage.getItem(storageKey(resModel)) === "1";
            } catch {
                return false;
            }
        }

        function setHidden(resModel, hidden) {
            try {
                browser.localStorage.setItem(storageKey(resModel), hidden ? "1" : "0");
            } catch {
                // localStorage unavailable (private mode, quota): keep the
                // toggle working for the current page only.
            }
            bus.trigger("D1_CHATTER_TOGGLE", { resModel, hidden });
        }

        function toggle(resModel) {
            setHidden(resModel, !isHidden(resModel));
        }

        return { bus, isHidden, setHidden, toggle };
    },
};

registry.category("services").add("d1_chatter_toggle", d1ChatterToggleService);
