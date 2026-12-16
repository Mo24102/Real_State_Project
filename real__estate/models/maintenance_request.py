from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.exceptions import ValidationError
class MaintenanceRequest(models.Model):
    _name = 'maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char()
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one('real_estate.lease', domain="[('state', '=', 'active')]",)
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)

    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)

    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)

    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date()
    completion_date = fields.Date()
    actual_cost = fields.Float()
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')
    actual_cost = fields.Float(string='Actual Cost')
    fee_percent = fields.Float(string='Fee %', default=30.0)
    service_fee = fields.Float(string='Service Fee (30%)',
                               compute='_compute_total_cost', store=True)
    total_cost = fields.Float(string='Total Cost',
                              compute='_compute_total_cost', store=True)

    def action_submit(self):
        self.ensure_one()
        self.state = 'submitted'

    def action_assign(self):
        self.ensure_one()
        if not self.assigned_to:
            raise UserError('Please assign a technician before assigning the request.')
        self.state = 'assigned'

    def action_start(self):
        self.ensure_one()
        self.state = 'in_progress'

    def action_done(self):
        self.ensure_one()
        self.state = 'done'
        self.completion_date = fields.Date.today()

    def action_cancel(self):
        self.ensure_one()
        self.state = 'cancelled'

    def action_draft(self):
        self.ensure_one()
        self.state = 'draft'
    @api.depends('actual_cost', 'fee_percent')
    def _compute_total_cost(self):
        for rec in self:
            rec.service_fee = rec.actual_cost * rec.fee_percent / 100
            rec.total_cost = rec.actual_cost + rec.service_fee
    @api.depends('scheduled_date')
    def _check_scheduled_date(self):
        today = fields.Date.context_today(self)
        for rec in self:
            if rec.scheduled_date and rec.scheduled_date < today:
                raise ValidationError("The scheduled date cannot be in the past.")

    # def write(self, vals):
    #     if "scheduled_date" in vals
    #         scheduled_date = fields
