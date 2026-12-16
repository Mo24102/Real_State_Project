from odoo import fields, models


class PaymentWizard(models.TransientModel):
    _name = 'payment.wizard'
    _description = 'Lease Payment Wizard'

    lease_id = fields.Many2one(
        'real_estate.lease',
        required=True,
        domain=[('state', '=', 'active')],
    )
    due_date = fields.Date(required=True)
    amount = fields.Float(required=True)
    payment_date = fields.Date()
    payment_method_id = fields.Many2one('real_estate.payment.method')

    def action_submit_payment(self):
        self.ensure_one()
        payment = self.env['lease.payment'].create({
            'lease_id': self.lease_id.id,
            'due_date': self.due_date,
            'amount': self.amount,
            'payment_date': self.payment_date,
            'payment_method_id': self.payment_method_id.id,
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'lease.payment',
            'res_id': payment.id,
            'views': [(False, 'form')],
            'target': 'current',
        }
