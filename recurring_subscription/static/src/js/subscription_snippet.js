/** @odoo-module */
import { renderToElement } from "@web/core/utils/render";
import PublicWidget from "@web/legacy/js/public/public_widget";
import { rpc } from "@web/core/network/rpc";
PublicWidget.registry.get_product_tab = PublicWidget.Widget.extend({
    selector : '.subscription_section',
    async willStart() {
        const result = await rpc('/get_subscriptions', {});
        if(result){
            this.$target.empty().html(renderToElement('dynamic_snippet.subscription_data', {result: result}))
        }
    },
});
