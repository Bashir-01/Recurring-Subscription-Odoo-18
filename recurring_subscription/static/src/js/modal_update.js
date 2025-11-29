/** @odoo-module **/

import PublicWidget from "@web/legacy/js/public/public_widget";

PublicWidget.registry.EditSubscriptionModal = PublicWidget.Widget.extend({
    selector: '.edit-subscription',

    events: {
        'click': '_onClickSubscription',
    },
    _onClickSubscription: function (ev) {
        ev.preventDefault();

        const $btn = $(ev.currentTarget);

        const name = $btn.data('name');
        const id = $btn.data('id');
        const partner_id = $btn.data('partner');
        const product_id = $btn.data('product');
        const date = $btn.data('date');
        const next_billing_date = $btn.data('next_billing_date');
        const due_date = $btn.data('due_date');
        const recurring_amount = $btn.data('recurring_amount');

        $('#modal-id').val(id);
        $('#modal-name').val(name);
        $('#modal-partner').val(partner_id);
        $('#modal-product').val(product_id);
        $('#modal-date').val(date);
        $('#modal-next_billing_date').val(next_billing_date);
        $('#modal-due_date').val(due_date);
        $('#modal-recurring_amount').val(recurring_amount);

    },
});

PublicWidget.registry.EditCreditModal = PublicWidget.Widget.extend({
    selector: '.edit-credit',

    events: {
        'click': '_onClickCredit',
    },

    _onClickCredit: function (ev) {
        ev.preventDefault();

        const $btn = $(ev.currentTarget);

        const id = $btn.data('id');
        const subscription_id = $btn.data('sub_id');
        const period_date = $btn.data('period_date');
        const credit_amount = $btn.data('credit_amount');

        $('#modal-credit_id').val(id);
        $('#modal-subscription_id').val(subscription_id);
        $('#modal-period_date').val(period_date);
        $('#modal-credit_amount').val(credit_amount);
    },
});
