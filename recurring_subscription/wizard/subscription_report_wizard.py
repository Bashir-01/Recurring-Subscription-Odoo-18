# -*- coding: utf-8 -*-
from odoo import fields, models

class SubscriptionReportWizard(models.TransientModel):
    _name = 'subscription.report.wizard'
    _description = 'Subscription Report Wizard'

    subscription_ids = fields.Many2many('recurring.subscription',
                                        string='Subscriptions')
    filter = fields.Selection(selection=[('daily','Daily'),
                                         ('weekly','Weekly'),
                                         ('monthly','Monthly'),
                                         ('yearly','Yearly'),
                                         ('custom','Custom'),],string='Filter')
    date_from = fields.Date('Date From: ')
    date_to = fields.Date('Date To: ')

    def action_print_report(self):
        data = {
            'filter' : self.filter,
            'date_from' : self.date_from,
            'date_to' : self.date_to,
            'sub_ids' : self.subscription_ids.ids
        }
        return self.env.ref(
            'recurring_subscription.action_report_subscription').report_action(
            None,data=data
        )

    def action_print_xlsx_report(self):
        data = {
            'filter': self.filter,
            'date_from': self.date_from,
            'date_to': self.date_to,
            'sub_ids': self.subscription_ids.ids
        }
        return self.env[('report.recurring_subscription.report_subscription'
                         '')].action_print_xlsx_report(data)
