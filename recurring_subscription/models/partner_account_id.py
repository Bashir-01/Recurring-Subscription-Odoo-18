# -*- coding: utf-8 -*-
from odoo import fields,models

class PartnerAccountId(models.Model):

    _name = 'partner.account.id'
    _description = 'Partner Account ID'
    _rec_name = 'account'

    account = fields.Char("Name",required=True)
