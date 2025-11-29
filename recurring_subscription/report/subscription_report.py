# -*- coding: utf-8 -*-
import calendar
from datetime import timedelta
import io
import json

from odoo import api,fields,models
from odoo.exceptions import ValidationError
from odoo.tools import json_default,html2plaintext
import xlsxwriter


class SubscriptionReport(models.AbstractModel):
    _name = 'report.recurring_subscription.report_subscription'

    def _get_report_data(self,data):
        query = """ 
                SELECT sub.id AS id, sub.name AS subscription_name,
                terms_and_conditions as terms,partner.name AS customer,
                pt.name AS product,recurring_amount,total,
                state FROM recurring_subscription AS sub
                INNER JOIN res_partner AS partner on partner.id = sub.partner_id
                INNER JOIN product_product AS product on product.id = 
                sub.product_id
                INNER JOIN product_template AS pt on pt.id = 
                product.product_tmpl_id WHERE sub.state = 'done'
                """
        params = []
        today = fields.date.today()
        start = fields.date.today()
        month = calendar.month_name[fields.date.today().month]
        year = fields.date.today().year

        if data['sub_ids']:
            tuple_ids = tuple(data['sub_ids'])
            params.append(tuple_ids)
            query += """ AND sub.id in %s"""
        if data['filter']:
            today = fields.date.today()
            if data['filter'] == 'daily':
                query += """ AND sub.date = '%s' """ % (today)
            elif data['filter'] == 'weekly':
                start = today - timedelta(days=today.weekday())
                query += """ AND sub.date >= '%s' AND sub.date <= '%s' """ % (
                    start, today)
            elif data['filter'] == 'monthly':
                start = today.replace(day=1)
                query += """ AND sub.date >= '%s' AND sub.date <= '%s' """ % (
                    start, today)
            elif data['filter'] == 'yearly':
                start = today.replace(month=1, day=1)
                query += """ AND sub.date >= '%s' AND sub.date <= '%s' """ % (
                    start, today)
            elif data['filter'] == 'custom':
                if data['date_from']:
                    query += """ AND sub.date >= '%s' """ % (data['date_from'])

                if data['date_to']:
                    query += """ AND sub.date <= '%s' """ % (data['date_to'])

                if not data['date_from']:
                    raise ValidationError('From Date is Required')

        query += """ ORDER BY sub.id; """
        self.env.cr.execute(query, params)
        records = self.env.cr.dictfetchall()
        data['records'] = records
        data['today'] = today
        data['start'] = start
        data['month'] = month
        data['year'] = year
        return data

    @api.model
    def _get_report_values(self,docids,data=None):
        data = self._get_report_data(data)

        return {
            'doc_ids' : docids,
            'doc_model' : 'recurring.subscription',
            'data' : data,
        }

    def action_print_xlsx_report(self,data=None):
        data = self._get_report_data(data)
        return {
            'type': 'ir.actions.report',
            'data': {
                'model' : 'report.recurring_subscription.report_subscription',
                'options' : json.dumps(data, default=json_default),
                'output_format' : 'xlsx',
                'report_name' : 'Subscription Report'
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
            {'align': 'center', 'font_size': '12px',"font_color": 'blue'})
        terms_format = workbook.add_format(
            {'align': 'center', 'font_size': '11px', "font_color": 'purple'})
        header_space = workbook.add_format(
            {'right' : 1,"bg_color": '#bdbd91'}
        )
        bg_format = workbook.add_format(
            {"bg_color": '#bdbd91'}
        )

        sheet.merge_range('A1:E4', 'SUBSCRIPTION REPORT', head)
        sheet.write('A6', None, bg_format)
        sheet.write('B6', None, bg_format)
        sheet.write('A7', None, bg_format)
        sheet.write('B7', None, bg_format)
        sheet.write('A8', None, bg_format)
        sheet.write('B8', None, bg_format)
        sheet.write('A9', None, bg_format)
        sheet.write('B9', None, bg_format)
        sheet.write('A5','Print Date :',cell_format)
        sheet.merge_range('C5:E9', None, header_space)
        sheet.write_datetime('B5',fields.datetime.today(),date_format)
        if data['filter'] == 'daily':
            sheet.write('A6', 'Date :', cell_format)
            sheet.write('B6',data['today'], cell_format)
        elif data['filter'] == 'weekly':
            sheet.write('A6', 'Date Start :', cell_format)
            sheet.write('B6', data['start'], cell_format)
            sheet.write('A7', 'Date End :', cell_format)
            sheet.write('B7', data['today'], cell_format)
        elif data['filter'] == 'monthly':
            sheet.write('A6', 'Month :', cell_format)
            sheet.write('B6', data['month'], cell_format)
        elif data['filter'] == 'yearly' :
            sheet.write('A6', 'Year :', cell_format)
            sheet.write('B6', data['year'], cell_format)
        elif data['filter'] == 'custom':
            if data['date_from']:
                sheet.write('A6', 'Date Start :', cell_format)
                sheet.write('B6', data['date_from'], cell_format)
            if data['date_to']:
                sheet.write('A7', 'Date End :', cell_format)
                sheet.write('B7', data['date_to'], cell_format )

        row = 9
        col = 0
        sheet.set_column(0,0,12)
        sheet.set_column(1, 3, 30)
        sheet.set_column(4, 7, 18)

        i = 1
        for subscription in data['records']:
            sheet.set_row(row, 35)
            sheet.write(row, col, i, sub_head)
            i += 1
            sheet.write(
                row, col + 1, subscription['subscription_name'], sub_head)
            row += 1
            sheet.set_row(row,30)
            sheet.write(row, col , 'Customer', table_head)
            sheet.write(row, col + 1, 'Product', table_head)
            sheet.write(row, col + 2, 'Amount', table_head)
            sheet.write(row, col + 3, 'Total Credit', table_head)
            sheet.write(row, col + 4, 'State', table_head)
            row += 1
            sheet.set_row(row, 20)
            sheet.write(row, col,subscription['customer'],table_body)
            sheet.write(
                row, col + 1,subscription['product']['en_US'],table_body)
            sheet.write(
                row, col + 2,subscription['recurring_amount'],table_body)
            sheet.write(row, col + 3,subscription['total'],table_body)
            sheet.write(row, col + 4,subscription['state'],table_body)
            row += 1
            if subscription['terms']:
                sheet.write(row,col,'Terms :',terms_format)
                sheet.write(row,col + 1,html2plaintext(subscription['terms']),
                            terms_format)
                sheet.set_row(row, 18)
                row += 1


        workbook.close()
        output.seek(0)
        response.stream.write(output.read())
        output.close()
