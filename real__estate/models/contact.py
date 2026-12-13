# -*- coding: utf-8 -*-

from odoo import models, fields


class Contact(models.Model):
    _inherit = 'res.partner'

    is_tenant = fields.Boolean(
        string='Is Tenant',
        default=True,
    )