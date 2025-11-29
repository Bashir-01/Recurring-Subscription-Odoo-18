from re import search

from odoo import http
from odoo.http import request
import uuid

class SubscriptionSnippet(http.Controller):
    @http.route('/get_subscriptions', auth="public", type='json',
                website=True)
    def get_subscriptions(self):
        """Get the subscriptions for the snippet."""
        subscriptions = request.env[
            'recurring.subscription'].sudo().search_read(
            [('recurring_amount', '>', 400)], fields=['name', 'product_image',
                                                      'id']
        )
        values = {
            'subscriptions': subscriptions,
        }
        return values

class CarouselSnippet(http.Controller):
    @http.route('/latest_credits', auth="user", type='json',
                website=True)
    def get_credits_carousel(self):
        """Get the credits for the Carousel."""
        if request.env.user.has_group('base.group_portal'):
            credits = request.env[
                'recurring.subscription.credit'].sudo().search_read(
                [('partner_id','=',request.env.user.partner_id.id),
                 ('state','=','fully_approved')],
                order='id desc', fields=['id', 'recurring_subscription_id',
                                             'credit_amount',
                                             'subscription_image','product_id']
            )
        else:
            credits = request.env[
                'recurring.subscription.credit'].sudo().search_read(
                [],order='id desc', fields=['id','recurring_subscription_id',
                                        'credit_amount','subscription_image',
                                            'product_id']
            )

        carousel_id = uuid.uuid4()
        values = {
            'subscriptions': credits,
            'carousel_id' : carousel_id
        }
        return values
