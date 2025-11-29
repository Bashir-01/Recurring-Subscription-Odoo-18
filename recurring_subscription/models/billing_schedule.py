# -*- coding: utf-8 -*-
from odoo import api, fields, models, Command

class RecurringSubscriptionBillingSchedule(models.Model):
    _name = 'recurring.billing.schedule'
    _description = 'Recurring Billing Schedule'
    _inherit = 'mail.thread'
    _sql_constraints = [
        ('unique_schedule_name', 'UNIQUE(name)',
         'The Name of the Billing Schedule Must Be Unique')
    ]

    name = fields.Char('Name',required=True)
    simulation = fields.Boolean('Simulation',default=False)
    period = fields.Date('Period',required=True)
    partner_ids = fields.Many2many('res.partner',
                                   string='Customer',required=True)
    active = fields.Boolean('Active',default=True)

    recurring_subscription_ids = fields.Many2many(
        'recurring.subscription',
        string='Recurring Subscription',
    )
    currency_id = fields.Many2one('res.currency',
                                  string="Currency",default=lambda self:
                                    self.env.company.currency_id,
                                  )
    total_credit_amount = fields.Monetary('Total Credit Amount',
                                          required=True,
                                          compute='_compute_total_credit',
                                          )

    subscription_count = fields.Integer('Subsription Count',
                                        compute='_compute_subscriptions')

    credit_ids = fields.Many2many('recurring.subscription.credit',
                                 string='Credits',
                                  )
    invoice_count = fields.Integer('Invoice Count',
                                   compute='_compute_invoice_count')

    company_id = fields.Many2one('res.company', string='Company',
                                 default=lambda self: self.env.company)

    @api.onchange('recurring_subscription_ids')
    def onchange_recurring_subscriptions(self):
        subscriptions = self.env['recurring.subscription'].search([(
            'billing_schedule_id','=',self._origin.id)])
        for subscription in subscriptions:
            subscription.billing_schedule_id = None
        self.update({
            'credit_ids':[(fields.Command.clear())]
        })
        if self.recurring_subscription_ids:
            for rec in self.recurring_subscription_ids:
                subscription = self.env['recurring.subscription'].browse(
                    rec._origin.id)
                subscription.billing_schedule_id = self._origin.id
                credits = self.env['recurring.subscription.credit'].search([
                                    ('recurring_subscription_id', '=',
                              rec._origin.id),('state','=','fully_approved')])
                for credit in credits:
                    self.update({
                        'credit_ids': [(fields.Command.link(credit.id))]
                    })

    def _compute_invoice_count(self):
        for record in self:
            record.invoice_count = self.env['account.move'].search_count([
                ('invoice_origin','in',
                 self.recurring_subscription_ids.mapped('name'))
            ])

    @api.depends('recurring_subscription_ids')
    def _compute_subscriptions(self):
        for record in self:
            if record.recurring_subscription_ids:
                record.subscription_count = len(
                    record.recurring_subscription_ids)
            else:
                record.subscription_count = 0

    def _compute_total_credit(self):
        for record in self:
            subscriptions = self.env['recurring.subscription'].search([
                ('billing_schedule_id','=',record.id),('state','in',
                                                       ['confirm','done'])
            ])
            sum = 0
            for subscription in subscriptions:
                sum += subscription.total
            record.total_credit_amount = sum

    def create_invoice(self,subscription):
        invoice_lines =[Command.create({
                         'name': subscription.product_id.name,
                         'quantity': 1,
                         'price_unit': subscription.recurring_amount
                     })]
        valid_credit = (
            self.env['recurring.subscription.credit'].search(
            [('recurring_subscription_id', '=', subscription.id)
                    , ('state', '=', 'fully_approved'),
                 ('credit_amount', '<=', subscription.recurring_amount)
                 ], order='credit_amount desc,create_date asc',limit=1
            ))

        if valid_credit:
            invoice_lines.append(Command.create({
                         'name': 'Credit',
                         'quantity': 1,
                         'price_unit': - valid_credit.credit_amount
                     }))

        invoice = self.env['account.move'].search([
            ('invoice_origin','=',subscription.name)
        ])

        if invoice:
            invoice.write({
                'invoice_line_ids' : [Command.clear()]
                }
            )
            invoice.write(
                {'partner_id': subscription.partner_id.id,
                 'move_type': 'out_invoice',
                 'invoice_line_ids': invoice_lines,
                 'invoice_origin': subscription.name
                 }
            )
        else:
            invoice = self.env['account.move'].create(
                {'partner_id': subscription.partner_id.id,
                 'move_type': 'out_invoice',
                 'invoice_line_ids': invoice_lines,
                 'invoice_origin' : subscription.name
                 }
            )
        return invoice

    def action_invoice(self):
        for subscription in self.recurring_subscription_ids:
            self.create_invoice(subscription)

        self.write(
            {'active' : False}
        )

    def create_invoice_scheduler(self):
        date_today = fields.datetime.today()
        valid_subscriptions = self.env['recurring.subscription'].search([
            ('due_date','<',date_today),('state','=','confirm')
        ])
        for subscription in valid_subscriptions:
            self.create_invoice(subscription)

    def action_smart_invoice(self):
        return {
            "name": "Invoice",
            "type": "ir.actions.act_window",
            "view_mode": "list,form",
            "res_model": "account.move",
            "domain": [('move_type','=','out_invoice'),
                       ('invoice_origin','in',
                        self.recurring_subscription_ids.mapped('name'))],
        }
