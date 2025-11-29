# -*- coding: utf-8 -*-
{
    'name' : 'Recurring Subscription',
    'version' : '18.0.1.1.1',
    'summary' : 'Recurring Subscription Application in Odoo 18',
    'sequence' : '3',
    'application' : True,
    'category' : 'Sales',
    'description' : 'This module helps manage recurring subscriptions'
                    ' for customers and allows subscription credits',
    'author' : 'Cybrosys Techno Solutions',
    'website' : 'https://www.cybrosys.com',
    'maintainer' : 'Cybrosys Techno Solutions',
    'support' : 'Cybrosys Techno Solutions',
    'license' : 'LGPL-3',
    "depends": ["base","product","mail","crm",'web','website'],
    'data' : [
        'security/security.xml',
        'security/ir.model.access.csv',
        'wizard/subscription_report_wizard_view.xml',
        'wizard/subscription_credit_report_wizard_view.xml',
        'data/product_data.xml',
        'data/email_template.xml',
        'data/order_sequence.xml',
        'report/ir_actions_report.xml',
        'report/subscription_report.xml',
        'report/subscription_credit_report.xml',
        'views/recurring_subscription_views.xml',
        'views/recurring_subscription_credit_views.xml',
        'views/recurring_subscription_billing_schedule_views.xml',
        'views/res_partner_views.xml',
        'views/crm_lead_views.xml',
        'views/create_invoice_scheduler.xml',
        'views/multi_company_rules.xml',
        'views/recurring_subscription_menus.xml',
        'views/recurring_subscription_website_form.xml',
        'views/recurring_credit_website_form.xml',
        'views/recurring_subscription_website_view.xml',
        'views/recurring_credit_website_view.xml',
        'views/subscription_snippet_view.xml',
        'views/snippets/credit_carousel.xml',
    ],
    'assets' : {
        'web.assets_backend' : [
            'recurring_subscription/static/src/js/action_manager.js',
        ],
        'web.assets_frontend' : [
            'recurring_subscription/static/src/js/subscription_form.js',
            'recurring_subscription/static/src/js/modal_update.js',
            'recurring_subscription/static/src/xml'
            '/subscription_highlight_content.xml',
            'recurring_subscription/static/src/js/subscription_snippet.js',
            'recurring_subscription/static/src/js/credit_carousel.js',
            'recurring_subscription/static/src/xml'
            '/credits_carousel_content.xml'
        ]
    }
}
