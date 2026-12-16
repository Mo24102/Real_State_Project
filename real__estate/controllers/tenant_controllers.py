from odoo import http
from odoo.http import request
from werkzeug.exceptions import Forbidden


class TenantController(http.Controller):

    @http.route('/tenants', type='http', auth='user', website=True)
    def tenant_listing(self):
        if not request.env.user.has_group('base.group_user'):
            raise Forbidden()

        tenants = request.env['real_estate.tenant'].search([
            ('active', '=', True),
        ], order='name asc')
        return request.render('real__estate.tenant_listing_page', {
            'tenants': tenants,
        })
