# -*- coding: utf-8 -*-
import io
import json

from odoo import api,fields,models
from odoo.tools import json_default
import xlsxwriter

class SubscriptionCreditReport(models.AbstractModel):
    _name = 'report.recurring_subscription.report_subscription_credit'

    def _get_report_data(self, data):
        query = """ 
                SELECT sub.name as subscription_name, partner.name as customer,
                cr.credit_amount as amount,
                sub.recurring_amount - cr.credit_amount as
                amount_pending,sub.due_date,cr.state as state from 
                recurring_subscription_credit as cr
                INNER JOIN recurring_subscription as sub on sub.id = 
                cr.recurring_subscription_id
                INNER JOIN res_partner as partner on partner.id = sub.partner_id
                """
        params = []
        if data['sub_ids']:
            tuple_ids = tuple(data['sub_ids'])
            params.append(tuple_ids)
            query += """ WHERE sub.id in %s"""
        if data['state']:
            if data['sub_ids']:
                query += """ AND """
            else:
                query += """ WHERE """
            query += """ cr.state = '%s' """ % (data['state'])
        if data['date_from']:
            if data['state'] or data['sub_ids']:
                query += """ AND """
            else:
                query += """ WHERE """
            query += """ cr.period_date >= '%s' """ % (data['date_from'])
        if data['date_to']:
            if data['date_to'] or data['state'] or data['sub_ids']:
                query += """ AND """
            else:
                query += """ WHERE """
            query += """ cr.period_date <= '%s' """ % (data['date_to'])

        self.env.cr.execute(query, params)
        records = self.env.cr.dictfetchall()
        data['records'] = records

        return data

    @api.model
    def _get_report_values(self, docids, data=None):
        data = self._get_report_data(data)

        return {
            'doc_ids': docids,
            'doc_model': 'recurring.subscription.credit',
            'data': data,
        }

    def action_print_xlsx_report(self,data=None):
        data = self._get_report_data(data)
        return {
            'type': 'ir.actions.report',
            'data': {
                'model' :
                    'report.recurring_subscription.report_subscription_credit',
                'options' : json.dumps(data, default=json_default),
                'output_format' : 'xlsx',
                'report_name' : 'Credit Report'
            },
            'report_type' : 'xlsx'
        }

    def get_xlsx_report(self, data, response):
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        sheet = workbook.add_worksheet()
        date_format = workbook.add_format({'num_format': 'dd/mm/yy',
                                           'align' : 'center',
                                           "bg_color": '#bdbd91'
                                           })
        cell_format = workbook.add_format(
            {'font_size': '12px', 'align': 'center',
             "bg_color": '#bdbd91'})
        head = workbook.add_format(
            {'align': 'center', 'bold': True, 'font_size': '20px',
             "bg_color": '#bdbd91','right': 1,})
        table_head = workbook.add_format(
            {'align': 'center', 'bold': True, 'font_size': '15px', 'border':
                True,"bg_color": '#8a8a5c'})
        table_body = workbook.add_format(
            {'align': 'center','font_size': '12px', 'border':
                True})
        sub_head = workbook.add_format(
            {'align': 'center', 'font_size': '12px', "font_color": 'blue'})
        header_space = workbook.add_format(
            {'right' : 1,"bg_color": '#bdbd91'}
        )
        bg_format = workbook.add_format(
            {"bg_color": '#bdbd91'}
        )


        if data['state']:
            sheet.merge_range('A1:D4', 'SUBSCRIPTION CREDIT REPORT', head)
            sheet.merge_range('C5:D9', None, header_space)
        else:
            sheet.merge_range('A1:E4', 'SUBSCRIPTION CREDIT REPORT', head)
            sheet.merge_range('C5:E9', None, header_space)
        sheet.write('A6', None, bg_format)
        sheet.write('B6', None, bg_format)
        sheet.write('A7', None, bg_format)
        sheet.write('B7', None, bg_format)
        sheet.write('A8', None, bg_format)
        sheet.write('B8', None, bg_format)
        sheet.write('A9', None, bg_format)
        sheet.write('B9', None, bg_format)
        sheet.write('A5','Print Date :',cell_format)

        sheet.write_datetime('B5',fields.datetime.today(),date_format)
        if data['date_from']:
            sheet.write('A6', 'Date Start :', cell_format)
            sheet.write('B6', data['date_from'], cell_format)
        if data['date_to']:
            sheet.write('A7', 'Date End :', cell_format)
            sheet.write('B7', data['date_to'], cell_format )
        if data['state']:
            sheet.write('A8', 'State :', cell_format)
            sheet.write('B8', data['state'], cell_format )

        sheet.set_row(4, 20)
        sheet.set_row(5, 20)
        sheet.set_row(6, 20)
        sheet.set_row(7, 20)
        sheet.set_row(8, 20)

        row = 9
        col = 0
        sheet.set_column(0,0,12)
        sheet.set_column(1, 4, 30)
        sheet.set_column(5, 7, 18)

        i = 1
        for credit in data['records']:
            sheet.set_row(row, 30)
            sheet.write(row, col, i, sub_head)
            i += 1
            sheet.write(
                row, col + 1, credit['subscription_name'], sub_head)
            row += 1
            sheet.set_row(row, 35)
            sheet.write(row, col, 'Customer', table_head)
            sheet.write(row, col + 1, 'Amount Applied', table_head)
            sheet.write(row, col + 2, 'Amount Pending', table_head)
            sheet.write(row, col + 3, 'Due Date', table_head)
            if not data['state']:
                sheet.write(row, col + 4, 'State', table_head)
            row += 1
            sheet.set_row(row, 20)
            sheet.write(row, col,credit['customer'],table_body)
            sheet.write(
                row, col + 1,credit['amount'],table_body)
            sheet.write(
                row, col + 2,credit['amount_pending'],table_body)
            sheet.write(
                row, col + 3, credit['due_date'], table_body)
            if not data['state']:
                sheet.write(row, col + 4,credit['state'],table_body)
            row += 1


        workbook.close()
        output.seek(0)
        response.stream.write(output.read())
        output.close()
