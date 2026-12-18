import { registry } from "@web/core/registry";

/**
 * Hide and show the chatter of a contact form through the gear menu and
 * check that the chatter really leaves / re-enters the rendered form.
 */
registry.category("web_tour.tours").add("d1_chatter_toggle_auto.toggle", {
    steps: () => [
        {
            trigger: ".o_form_view .o-mail-Chatter",
        },
        {
            trigger: ".o_cp_action_menus button",
            run: "click",
        },
        {
            trigger: ".d1_chatter_toggle_item:contains('Hide chatter')",
            run: "click",
        },
        {
            trigger: ".o_form_view:not(:has(.o-mail-Chatter))",
        },
        {
            trigger: ".o_cp_action_menus button",
            run: "click",
        },
        {
            trigger: ".d1_chatter_toggle_item:contains('Show chatter')",
            run: "click",
        },
        {
            trigger: ".o_form_view .o-mail-Chatter",
        },
    ],
});
