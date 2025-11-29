# -*- coding: utf-8 -*-
from odoo import fields,models

class CrmLead(models.Model):

    _inherit = 'crm.lead'
    _sql_constraints = [
        ('unique_order','UNIQUE(order)','Order ID must be unique')
    ]

    order = fields.Char('Order ID')
