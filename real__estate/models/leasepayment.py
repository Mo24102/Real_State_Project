from odoo import models, fields, api
from odoo.exceptions import ValidationError
class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'

    name = fields.Char(string='Lease Reference', required=True, readonly=True, default='New')
    lease_id = fields.Many2one('real_estate.lease', string='Lease', required=True, ondelete='cascade',domain="[('state', '=', 'active')]")
    due_date = fields.Date(string='Due Date', required=True, tracking=True)
    amount = fields.Float(string='Amount Due', required=True, tracking=True)
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_method_id = fields.Many2one(
        'real_estate.payment.method',
        string='Payment Method',
    )
    
    @api.constrains("payment_method_id", "lease_id")
    def _check_payment(self):
        for rec in self:    
           if rec.payment_method_id and rec.lease_id.tenant_id.preferd_payment_method_id:
               if rec.lease_id.tenant_id.preferd_payment_method_id != rec.payment_method_id:
                   raise ValidationError("Cannot use Cash payment method when the tenant's preferred method is Bank.")