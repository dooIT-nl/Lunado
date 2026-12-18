import { useBus, useService } from "@web/core/utils/hooks";
import { patch } from "@web/core/utils/patch";
import { render } from "@web/owl2/utils";
import { FormRenderer } from "@web/views/form/form_renderer";

/**
 * The mail module decides where the chatter is rendered in
 * FormRenderer.mailLayout() ("SIDE_CHATTER", "BOTTOM_CHATTER", "COMBO",
 * "NONE"). Returning "NONE" for a model the user has hidden leaves the
 * chatter out of the rendered form entirely, so the sheet takes the full
 * width without any CSS or DOM manipulation.
 */
patch(FormRenderer.prototype, {
    setup() {
        super.setup();
        this.d1ChatterToggle = useService("d1_chatter_toggle");
        useBus(this.d1ChatterToggle.bus, "D1_CHATTER_TOGGLE", ({ detail }) => {
            if (detail.resModel === this.props.record.resModel) {
                render(this);
            }
        });
    },

    mailLayout(hasAttachmentContainer) {
        if (this.d1ChatterToggle.isHidden(this.props.record.resModel)) {
            return "NONE";
        }
        return super.mailLayout(hasAttachmentContainer);
    },
});
