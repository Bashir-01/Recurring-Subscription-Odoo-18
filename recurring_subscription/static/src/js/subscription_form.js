/** @odoo-module **/

import PublicWidget from "@web/legacy/js/public/public_widget";

PublicWidget.registry.SubscriptionForm = PublicWidget.Widget.extend({
    selector: '.subscription-form',

    start: function () {
        this._SetDate();
        this._DateChange();
    },

    _SetDate: function () {
        const today = new Date();
        const formatted_today = today.toISOString().split('T')[0];

        $('#subscription-date').val(formatted_today);

        const due_date = new Date(today);
        due_date.setDate(due_date.getDate() + 15);
        $('#due-date').val(due_date.toISOString().split('T')[0]);
    },

    _DateChange: function () {
        $('#subscription-date').on('change', () => {
            const selected_date = new Date($('#subscription-date').val());
            if (!isNaN(selected_date)) {
                const due_date = new Date(selected_date)
                due_date.setDate(due_date.getDate() + 15);
                $('#due-date').val(due_date.toISOString().split('T')[0]);
            }
        });
    },
});
