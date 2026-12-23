from odoo import models, fields, api
from odoo.exceptions import ValidationError
from dateutil.relativedelta import relativedelta

class Lease(models.Model):
    _name = 'real_estate.lease'
    _description = 'Property Lease Agreement'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(
        string='Lease Reference', required=True, readonly=True, default='New',
        tracking=True,
        copy=False,
        )
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True,
        tracking = True

    )
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        index=True,
        tracking = True
    )

    start_date = fields.Date(string='Start Date')
    end_date = fields.Date(string='End Date')
    duration_months = fields.Integer(
        string='Duration (Months)',
        compute='_compute_duration',
        store=True,
    )
    is_active = fields.Boolean(string='Currently Active', compute='_compute_is_active')
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    deposit_paid = fields.Float(string='Deposit Paid')
    payment_ids = fields.One2many(
        'lease.payment',
        'lease_id',
        string='Payments',
    )
    maintenance_request_ids = fields.One2many(
        'maintenance.request',
        'lease_id',
        string='Maintenance Requests',
    )
    total_payment = fields.Float(
        string='Total Payments',
        compute='_compute_total_payment',
        store=True,
    )
    total_cost = fields.Float(
        string='Total Maintenance Cost',
        compute='_compute_total_cost',
        store=True,
    )
    notes = fields.Text(string='Notes')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)

    created_by = fields.Many2one(
        'res.users',
        string='Created By',
        default=lambda self: self.env.user,
        readonly=True,
        copy=False,
    )
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to generate lease reference"""
        today = fields.Date.today()
        for vals in vals_list:
            vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease')
            vals['start_date'] = today
            property_record = self.env['real_estate.property'].browse(vals['property_id'])
            tenant_record = self.env['real_estate.tenant'].browse(vals['tenant_id'])
            vals['monthly_rent'] = property_record.price
            vals['deposit_paid'] = property_record.price * 0.1
            vals['end_date'] = today + relativedelta(months=12)
            vals['notes'] = (
                f"Property: {property_record.name}, Tenant: {tenant_record.name}"
            )
        return super().create(vals_list)


    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for lease in self:
            if lease.start_date and lease.end_date and lease.end_date < lease.start_date:
                raise ValidationError(
                    'The lease end date cannot be earlier than the start date.'
                )


    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        """Calculate lease duration in months"""
        for record in self:
            if record.start_date and record.end_date:
                duration = record.end_date - record.start_date
                record.duration_months = int(duration.days / 30)
            else:
                record.duration_months = 0

    @api.depends('start_date', 'end_date', 'state')
    def _compute_is_active(self):
        """Check if lease is currently active"""
        today = fields.Date.today()
        for record in self:
            if record.state == 'active' and record.start_date and record.end_date:
                record.is_active = record.start_date <= today <= record.end_date
            else:
                record.is_active = False

    @api.depends('payment_ids.amount')
    def _compute_total_payment(self):
        for lease in self:
            lease.total_payment = sum(lease.payment_ids.mapped('amount'))

    @api.depends('maintenance_request_ids.total_cost')
    def _compute_total_cost(self):
        for lease in self:
            lease.total_cost = sum(lease.maintenance_request_ids.mapped('total_cost'))


    def action_active(self):
        self.write({'state': 'active'})

    def action_at_risk(self):
        self.write({'state': 'at_risk'})

    def get_tenant_name(self):
        """Get tenant name"""
        for record in self:
            record.write({'notes': record.tenant_id.name})


class LeaseBulkStatusWizard(models.TransientModel):
    _name = 'lease.bulk.status.wizard'
    _description = 'Bulk Update Lease Status'

    lease_ids = fields.Many2many(
        'real_estate.lease',
        string='Leases',
        readonly=True,
    )
    status = fields.Selection(
        [
            ('draft', 'Draft'),
            ('active', 'Active'),
            ('at_risk', 'At Risk'),
            ('expired', 'Expired'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        required=True,
    )

    def action_apply(self):
        self.ensure_one()
        if not self.lease_ids:
            return {'type': 'ir.actions.act_window_close'}

        self.lease_ids.write({'state': self.status})
        status_label = dict(self._fields['status'].selection).get(self.status)
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Lease Status Updated',
                'message': (f'Updated {len(self.lease_ids)} leases to {status_label}.'
                ),
                'type': 'success',
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }