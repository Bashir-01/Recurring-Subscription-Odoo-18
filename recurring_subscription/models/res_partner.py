# -*- coding: utf-8 -*-
from odoo import api,fields,models
import re
import random
import string
from odoo.exceptions import ValidationError

class ResPartner(models.Model):
    _inherit = 'res.partner'
    _sql_constraints = [
        ('unique_establishment', 'UNIQUE(establishment)',
         'Establishment ID Must Be Unique')
    ]

    establishment = fields.Char('Establishment ID')
    account_id = fields.Many2one('partner.account.id',
                                 string='Account ID',readonly=True)

    @api.model_create_multi
    def create(self,vals_list):
        for vals in vals_list:
            random_id = ''.join(random.choices(string.ascii_letters,k=3 )+
                                random.choices(string.digits,k=3) +
                                random.choices(string.punctuation,k=2))
            account = self.env['partner.account.id'].create(
                {
                    'account' : random_id
                }
            )
            vals['account_id'] = account.id

            return super().create(vals_list)

    def unlink(self):
        self.account_id.unlink()
        return super().unlink()

    @api.constrains('establishment')
    def _check_establishment(self):
        if self.establishment:
            for record in self:
                if record.establishment and not re.match(
                        r'^(?=.*[a-zA-Z]{3,})(?=.*\d{3,})'
                        r'(?=.*[@.#$!%?&]{2,})[A-Za-z\d@.#$!%?&]{8,}$',
                        record.establishment):
                    raise ValidationError('Establishment ID must contain 3 '
                                          'alphabets, 3 numbers and 2 '
                                          'special characters.')
