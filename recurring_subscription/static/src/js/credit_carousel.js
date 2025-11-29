/** @odoo-module */
import PublicWidget from "@web/legacy/js/public/public_widget";
import { rpc } from "@web/core/network/rpc";
import { renderToElement } from "@web/core/utils/render";
export function _chunk(array, size) {
    const result = [];
    for (let i = 0; i < array.length; i += size) {
        result.push(array.slice(i, i + size));
    }
    return result;
}

var LatestCredits = PublicWidget.Widget.extend({
        selector: '.latest-credits-snippet',
        willStart: async function () {
            const data = await rpc('/latest_credits', {})
            this.values = data
        },
        start: function () {
            const refEl = this.$el.find("#latest_carousel");
            const chunkData = _chunk(this.values.subscriptions, 4);
            const carousel_id = this.values.carousel_id
            refEl.html(renderToElement('recurring_subscription.latest_credits', {
                chunkData,
                carousel_id
            }))

        }
    });
PublicWidget.registry.latest_credits_carousel = LatestCredits;
return LatestCredits;
