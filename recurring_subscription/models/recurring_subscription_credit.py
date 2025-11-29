# -*- coding: utf-8 -*-
from odoo import api,fields,models

class RecurringSubscriptionCredit(models.Model):
    _name = 'recurring.subscription.credit'
    _description = 'Recurring Subscription Credit'
    _rec_name = 'recurring_subscription_id'
    _inherit = 'mail.thread'

    recurring_subscription_id = fields.Many2one(
                                    'recurring.subscription',
                                            string='Recurring Subscription',
                                            required=True
                                             )
    partner_id = fields.Many2one(related=
                                 'recurring_subscription_id.partner_id',
                                 string='Partner',
                                 )

    company_id = fields.Many2one('res.company', string='Company',
                                 default=lambda self: self.env.company,
                                 readonly=True)

    currency_id = fields.Many2one('res.currency',
                                  string="Currency",default=lambda self:
                                    self.env.company.currency_id,
                                  )
    subscription_image = fields.Binary(
        related='recurring_subscription_id.product_image',
        string='Subscription Image')

    product_id = fields.Many2one(
        related='recurring_subscription_id.product_id',string='Product')

    credit_amount = fields.Monetary('Credit Amount',required=True)
    state = fields.Selection(selection=[('pending','Pending'),
                                        ('confirmed','Confirmed'),
                                        ('first_approved','First Approved'),
                                        ('fully_approved','Fully Approved'),
                                        ('rejected','Rejected')
                                        ],default='pending',copy=False,
                                        string='Status',tracking=True
                             )
    period_date = fields.Date('Period Date',required=True)

    establishment = fields.Char(related=
                                'partner_id.establishment',
                                string='Establishment ID')

    due_date = fields.Date(related='recurring_subscription_id.due_date',
                           string='Due Date')

    @api.onchange('credit_amount')
    def _onchange_credit_amount(self):
        if (self.credit_amount == 0 or self.credit_amount >
                self.recurring_subscription_id.recurring_amount):
            self.update({
                'recurring_subscription_id' : None
            })
