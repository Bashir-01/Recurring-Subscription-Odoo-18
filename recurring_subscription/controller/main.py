# -*- coding: utf-8 -*-
import json

from odoo import http
from odoo.exceptions import AccessDenied
from odoo.http import content_disposition, request
from odoo.http import serialize_exception as _serialize_exception
from odoo.tools import html_escape

class XLSXReportController(http.Controller):
    """XlsxReport generating controller"""
    @http.route('/xlsx_reports', type='http', auth='user',
                methods=['POST'], csrf=False)
    def get_report_xlsx(self, model, options, output_format, **kw):
        """
        Generate an XLSX report based on the provided data and return it as a
        response.
        """
        uid = request.session.uid
        report_obj = request.env[model].with_user(uid)
        options = json.loads(options)
        token = 'dummy-because-api-expects-one'
        try:
            if output_format == 'xlsx':
                response = request.make_response(
                    None,
                    headers=[
                        ('Content-Type', 'application/vnd.ms-excel'),
                        ('Content-Disposition',
                         content_disposition('Subscription Report' + '.xlsx'))
                    ]
                )
                report_obj.get_xlsx_report(options, response)
                response.set_cookie('fileToken', token)
                return response
        except Exception as e:
            se = _serialize_exception(e)
            error = {
                'code': 404,
                'message': 'Odoo Server Error',
                'data': se
            }
            return request.make_response(html_escape(json.dumps(error)))

class RecurringSubscriptionController(http.Controller):
    @http.route(['/website/recurring_subscriptions'], type="http",
                auth="public",
                website=True)
    def display_recurring_subscriptions(self,**kwargs):
        if request.env.user.has_group('base.group_user'):
            subscriptions = request.env['recurring.subscription'].sudo(
            ).search([('state','in',['confirm','done'])])
        elif request.env.user.has_group('base.group_portal'):
            subscriptions = request.env['recurring.subscription'].sudo(
            ).search([('partner_id','=',request.env.user.partner_id.id),
                      ('state','in',['confirm','done'])])
        else:
            subscriptions = request.env['recurring.subscription'].sudo(
            ).search([('state','in',['confirm','done'])])
        values = {
            'records' : subscriptions,
        }
        return request.render(
            "recurring_subscription.recurring_subscription_template",
                              values)

    @http.route(['/website/recurring_subscriptions/<int:pk>'], type="http",
                auth="public",
                website=True)
    def view_recurring_subscription(self,**kwargs):
        if request.env.user.has_group('base.group_portal'):
            if (request.env['recurring.subscription'].sudo().browse(
                    kwargs.get('pk')).partner_id.id !=
                    request.env.user.partner_id.id):
                raise AccessDenied('Nice Try. But Sorry')
            partners = request.env['res.partner'].sudo().browse(
                request.env.user.partner_id.id)
        else:
            partners = request.env['res.partner'].sudo().search([])
        products = request.env['product.product'].sudo().search([])
        subscription_id = kwargs.get('pk')
        subscription = (request.env['recurring.subscription'].sudo().
                        browse(subscription_id))
        credits = subscription.recurring_subscription_credit_ids.sudo().search([
            ('recurring_subscription_id', '=', subscription_id),
            ('state', '=', 'fully_approved')
        ])
        return request.render(
            'recurring_subscription.view_recurring_subscription_template',{
                'subscription' : subscription,
                'credits':credits,
                'partners': partners,
                'products': products
            })

    @http.route(['/website/recurring_subscriptions/<int:pk>/confirm'],
                type="http",
                auth="user",
                website=True)
    def action_confirm(self,**kwargs):
        subscription_id = kwargs.get('pk')
        subscription = (request.env['recurring.subscription'].sudo().
                        browse(subscription_id))
        subscription.write({
            'state' : 'confirm'
        }
        )
        return request.redirect('/website/recurring_subscriptions/'+
                                str(subscription_id))

    @http.route(['/website/recurring_subscriptions/<int:pk>/done'],
                type="http",
                auth="user",
                website=True)
    def action_done(self, **kwargs):
        subscription_id = kwargs.get('pk')
        subscription = (request.env['recurring.subscription'].sudo().
                        browse(subscription_id))
        subscription.write({
            'state': 'done'
        }
        )
        return request.redirect('/website/recurring_subscriptions/' +
                                str(subscription_id))

    @http.route(['/website/recurring_subscriptions/<int:pk>/cancel'],
                type="http",
                auth="user",
                website=True)
    def action_cancel(self, **kwargs):
        subscription_id = kwargs.get('pk')
        subscription = (request.env['recurring.subscription'].sudo().
                        browse(subscription_id))
        subscription.write({
            'state': 'cancel'
        }
        )
        return request.redirect('/website/recurring_subscriptions/' +
                                str(subscription_id))

    @http.route(['/website/recurring_subscriptions/<int:pk>/invoice'],
                type="http",
                auth="user",
                website=True)
    def action_invoice(self, **kwargs):
        subscription_id = kwargs.get('pk')
        subscription = (request.env['recurring.subscription'].sudo().
                        browse(subscription_id))
        schedule = request.env['recurring.billing.schedule'].search([
            ('recurring_subscription_ids','in',subscription.id),
        ],limit=1)
        if schedule:
            schedule.create_invoice(subscription)
        else:
            billing_schedule =  (request.env['recurring.billing.schedule'].
            create({
                'name' : subscription.name + 'billing',
                'partner_ids' : subscription.partner_id.ids,
                'period' : subscription.date,
                'recurring_subscription_ids' : subscription.ids
            }))
            billing_schedule.onchange_recurring_subscriptions()
            billing_schedule.action_invoice()
        return request.redirect('/website/recurring_subscriptions/' +
                                str(subscription_id))


class RecurringSubscriptionForm(http.Controller):
    @http.route(['/website/subscription/form'], type='http', auth="public",
                website=True)
    def subscription_form(self, **kw):
        if request.env.user.has_group('base.group_portal'):
            partners = request.env['res.partner'].sudo().browse(
                request.env.user.partner_id.id)
        else:
            partners = request.env['res.partner'].sudo().search([])
        products = request.env['product.product'].sudo().search([])
        return request.render(
            'recurring_subscription.subscription_form_template',
                              {'partner_id':partners,'product_id':products})
    @http.route(['/website/subscription/create'], type='http',
                auth="public",
                methods=['POST'], website=True, csrf=True)
    def create_subscription(self, **post):
        request.env['recurring.subscription'].sudo().create({
            'name': post.get('name'),
            'partner_id': post.get('partner_id'),
            'product_id' : post.get('product_id'),
            'date': post.get('date'),
            'due_date': post.get('due_date'),
            'next_billing_date': post.get('next_billing_date'),
            'recurring_amount' : post.get('recurring_amount')

        })
        return request.redirect(
            '/contactus-thank-you')

    @http.route(['/website/subscription/update'], type='http',
                auth="user",
                methods=['POST'], website=True, csrf=True)
    def update_subscription(self, **post):
        sub_id = int(post.get('sub_id'))
        subscription = request.env['recurring.subscription'].browse(sub_id)

        subscription.write({
            'name': post.get('name'),
            'partner_id': int(post.get('partner_id')),
            'product_id': int(post.get('product_id')),
            'date': post.get('date'),
            'due_date': post.get('due_date'),
            'next_billing_date': post.get('next_billing_date'),
            'recurring_amount': post.get('recurring_amount')
        })
        return request.redirect('/website/recurring_subscriptions/'+str(sub_id))

class RecurringCreditController(http.Controller):
    @http.route(['/website/recurring_credits'], type="http",auth="public",
                website=True)
    def display_recurring_credits(self,**kwargs):
        if request.env.user.has_group('base.group_portal'):
            subscriptions = request.env['recurring.subscription'].sudo().search(
                [('partner_id', '=', request.env.user.partner_id.id),   ],
                )
        else:
            subscriptions = request.env['recurring.subscription'].sudo().search(
                [])
        if request.env.user.has_group('base.group_user'):
            credits = request.env['recurring.subscription.credit'].sudo(
            ).search([])
        elif request.env.user.has_group('base.group_portal'):
            credits = request.env['recurring.subscription.credit'].sudo(
            ).search([('partner_id','=',request.env.user.partner_id.id),
                      ('state','=','fully_approved')
                      ])
        else:
            credits = request.env['recurring.subscription.credit'].sudo(
            ).search([('state','in',['first_approved','fully_approved',
                                     'confirmed'])])
        values = {
            'records' : credits,
            'subscriptions' : subscriptions
        }
        return request.render(
            "recurring_subscription.recurring_credit_template",
                              values)

    @http.route(['/website/recurring_credits/<int:pk>'], type="http",
                auth="public",
                website=True)
    def view_recurring_credit(self, **kwargs):
        credit_id = kwargs.get('pk')
        credit = (request.env['recurring.subscription.credit'].sudo().
                        browse(credit_id))
        return request.render(
            'recurring_subscription.view_recurring_credit_template', {
                'credit': credit
            })

    @http.route(['/website/recurring_credits/<int:pk>/pending'],
                type="http",
                auth="user",
                website=True)
    def action_pending(self, **kwargs):
        credit_id = kwargs.get('pk')
        credit = (request.env['recurring.subscription.credit'].sudo().
                        browse(credit_id))
        credit.write({
            'state': 'pending'
        }
        )
        return request.redirect('/website/recurring_credits/' +
                                str(credit_id))

    @http.route(['/website/recurring_credits/<int:pk>/confirmed'],
                type="http",
                auth="user",
                website=True)
    def action_confirmed(self, **kwargs):
        credit_id = kwargs.get('pk')
        credit = (request.env['recurring.subscription.credit'].sudo().
                  browse(credit_id))
        credit.write({
            'state': 'confirmed'
        }
        )
        return request.redirect('/website/recurring_credits/' +
                                str(credit_id))

    @http.route(['/website/recurring_credits/<int:pk>/first_approved'],
                type="http",
                auth="user",
                website=True)
    def action_first_approved(self, **kwargs):
        credit_id = kwargs.get('pk')
        credit = (request.env['recurring.subscription.credit'].sudo().
                  browse(credit_id))
        credit.write({
            'state': 'first_approved'
        }
        )
        return request.redirect('/website/recurring_credits/' +
                                str(credit_id))

    @http.route(['/website/recurring_credits/<int:pk>/fully_approved'],
                type="http",
                auth="user",
                website=True)
    def action_fully_approved(self, **kwargs):
        credit_id = kwargs.get('pk')
        credit = (request.env['recurring.subscription.credit'].sudo().
                  browse(credit_id))
        credit.write({
            'state': 'fully_approved'
        }
        )
        return request.redirect('/website/recurring_credits/' +
                                str(credit_id))

    @http.route(['/website/recurring_credits/<int:pk>/rejected'],
                type="http",
                auth="user",
                website=True)
    def action_rejected(self, **kwargs):
        credit_id = kwargs.get('pk')
        credit = (request.env['recurring.subscription.credit'].sudo().
                  browse(credit_id))
        credit.write({
            'state': 'rejected'
        }
        )
        return request.redirect('/website/recurring_credits/' +
                                str(credit_id))


class RecurringCreditForm(http.Controller):
    @http.route(['/website/credit/form'], type='http', auth="public",
                website=True)
    def credit_form(self, **kw):
        if request.env.user.has_group('base.group_portal'):
            subscriptions = request.env['recurring.subscription'].sudo().search(
                [('partner_id','=',request.env.user.partner_id.id)])
        else:
            subscriptions = request.env['recurring.subscription'].sudo().search(
                [])
        return request.render(
            'recurring_subscription.credit_form_template',
                              {'subscription_id':subscriptions,})
    @http.route(['/website/credit/create'], type='http', auth="public",
                methods=['POST'], website=True, csrf=True)
    def create_credit(self, **post):
        request.env['recurring.subscription.credit'].sudo().create({
            'recurring_subscription_id': post.get('subscription_id'),
            'period_date': post.get('period_date'),
            'credit_amount' : post.get('credit_amount'),
        })
        return request.redirect(
            '/contactus-thank-you')

    @http.route(['/website/credit/update'], type='http',
                auth="user",
                methods=['POST'], website=True, csrf=True)
    def update_credit(self, **post):
        credit_id = int(post.get('credit_id'))
        credit = request.env['recurring.subscription.credit'].browse(credit_id)

        credit.write({
            'recurring_subscription_id': int(post.get('subscription_id')),
            'period_date': post.get('period_date'),
            'credit_amount' : post.get('credit_amount'),
        })
        return request.redirect('/website/recurring_credits')

    @http.route(['/website/credit/delete/<int:pk>'], type='http',
                auth="user", website=True)
    def delete_credit(self, **kwargs):
        credit_id = int(kwargs.get('pk'))
        credit = request.env['recurring.subscription.credit'].browse(credit_id)
        if credit.exists():
            credit.sudo().unlink()

        return request.redirect('/website/recurring_credits')
