# -*- coding: utf-8 -*-
"""
    Main Model of Recurring Subscription
"""
from datetime import timedelta
from odoo import api,fields,models
from odoo.exceptions import ValidationError

class RecurringSubscription(models.Model):
    _name = 'recurring.subscription'
    _description = 'Recurring Subscription'
    _inherit = 'mail.thread'


    order = fields.Char('Order ID',copy=False,readonly=True,
                        tracking=True,default='New',
                        )
    name = fields.Char('Name',required=True)

    establishment = fields.Char(related='partner_id.establishment', copy=False,
                                required=True,readonly=False
                                )
    date = fields.Date('Date',
                       default=fields.Date.today(),
                       required=True,copy=False)
    due_date = fields.Date('Due Date',
                           default=fields.Date.today() + timedelta(days=15),
                           required=True,copy=False
                           )
    next_billing_date = fields.Date('Next Billing Date',required=True,
                                    copy=False)
    is_lead = fields.Boolean('Is Lead')
    partner_id = fields.Many2one('res.partner',string='Customer',
                                  required=True
                                  )
    description = fields.Text(string='Description')
    terms_and_conditions = fields.Html(string='Terms and Conditions')
    product_id = fields.Many2one('product.product',
                                 string='Product',required=True
                                 )
    product_image = fields.Binary( string='Image',store=True)

    company_id = fields.Many2one('res.company',string='Company',
                            default=lambda self: self.env.company)
    currency_id = fields.Many2one('res.currency',
                                  string="Currency",default=lambda self:
                                    self.env.company.currency_id,
                                  )
    recurring_amount = fields.Monetary('Recurring Amount',required=True)
    state = fields.Selection(selection=[('draft','Draft'),
                                        ('confirm','Confirm'),
                                        ('done','Done'),('cancel','Cancel')],
                                        default='draft',tracking=True,
                                        copy=False,string='Status'
                             )
    billing_schedule_id = fields.Many2one(
                            'recurring.billing.schedule',
                                       string='Billing Schedule',
                                        )

    recurring_subscription_credit_ids = fields.Many2many(
        'recurring.subscription.credit',
        string='Recurring Subscription Credits',
        compute='_compute_credits',
        readonly=False,
        copy=False,
    )

    total = fields.Float('Total Credits',compute='_compute_total',
                         copy=False,store=True
                         )
    invoice_count = fields.Integer('Invoice Count',
                                   compute='_compute_invoice_count')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals['order'] = self.env['ir.sequence'].next_by_code(
                'recurring.subscription')
        return super().create(vals_list)

    def action_confirm(self):
        self.ensure_one()
        self.write({'state': 'confirm'})

    def action_cancel(self):
        self.ensure_one()
        self.write({'state': 'cancel'})

    def action_done(self):
        self.ensure_one()
        self.write({'state': 'done'})
        self.action_send_email()

    def action_send_email(self):
        template = self.env.ref(
            'recurring_subscription.recurring_subscription_email_template')
        template.send_mail(self.id, force_send=True)

    def _compute_invoice_count(self):
        for record in self:
            record.invoice_count = self.env['account.move'].search_count([
                ('invoice_origin','=',
                 self.name)
            ])

    def _compute_credits(self):
            for record in self:
                credits = (
                    self.env['recurring.subscription.credit'].search([
                        ('recurring_subscription_id','=',record.id),
                        ('state','=','fully_approved')
                    ]).filtered(
                        lambda credit: credit.period_date < record.due_date))

                record.update(
                    {
                        'recurring_subscription_credit_ids':
                            [(fields.Command.set(credits.ids))]
                    }
                )

    @api.depends('recurring_subscription_credit_ids',
                 'recurring_subscription_credit_ids.credit_amount')
    def _compute_total(self):
        for record in self:
            record.total = sum( record.recurring_subscription_credit_ids.mapped(
                    'credit_amount'))

    @api.onchange('establishment')
    def _onchange_establishment(self):
        if self.establishment:
            partner = self.env['res.partner'].search([
                ('establishment', '=', self.establishment)
            ])
            if partner:
                self.write(
                    {
                        'partner_id': partner.id
                    }
                )
            else:
                raise ValidationError('No Partner Found')

    @api.constrains('recurring_amount')
    def _constraint_recurring_amount(self):
        if self.recurring_amount <= 0:
            raise ValidationError('Recurring Amount cannot be negative or 0')

    def action_smart_invoice(self):
        return {
            "name": "Invoice",
            "type": "ir.actions.act_window",
            "view_mode": "list,form",
            "res_model": "account.move",
            "domain": [('move_type', '=', 'out_invoice'),
                        ('invoice_origin', '=',self.name)],
              }
