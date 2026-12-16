from odoo import fields, models


class PaymentMethod(models.Model):
    _name = 'real_estate.payment.method'
    _description = 'Payment Method'
    name = fields.Char(string='Name', required=True)
