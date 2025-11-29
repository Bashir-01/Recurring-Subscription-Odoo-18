# -*- coding: utf-8 -*-
from odoo import  fields, models

class SubscriptionCreditReportWizard(models.TransientModel):
    _name = 'subscription.credit.report.wizard'
    _description = 'Subscription Credit Report Wizard'

    subscription_ids = fields.Many2many('recurring.subscription',
                                        string='Subscriptions')
    state = fields.Selection(selection=[('pending','Pending'),
                                        ('confirmed','Confirmed'),
                                        ('first_approved','First Approved'),
                                        ('fully_approved','Fully Approved'),
                                        ('rejected','Rejected')
                                        ],string='State')
    date_from = fields.Date('Date From: ')
    date_to = fields.Date('Date To: ')

    def action_print_report(self):
        data = {
            'state' : self.state,
            'date_from' : self.date_from,
            'date_to' : self.date_to,
            'sub_ids': self.subscription_ids.ids
        }
        return self.env.ref(
            'recurring_subscription.action_report_subscription_credit'
            '').report_action(
            None,data=data
        )

    def action_print_xlsx_report(self):
        data = {
            'state': self.state,
            'date_from': self.date_from,
            'date_to': self.date_to,
            'sub_ids': self.subscription_ids.ids
        }
        return self.env[(
            'report.recurring_subscription.report_subscription_credit'
                         '')].action_print_xlsx_report(data)
