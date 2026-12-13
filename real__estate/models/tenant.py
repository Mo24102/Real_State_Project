from odoo import models, fields, api
from odoo.exceptions import UserError
from odoo.exceptions import AccessError

class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True, tracking=True)
    email = fields.Char(string='Email', required=True, index=True, tracking=True)
    phone = fields.Char(string='Phone ' , required=True)
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth',tracking=True)
    age = fields.Integer(string='Age',tracking=True)
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    lease_ids = fields.One2many(
        'real_estate.lease',
        'tenant_id',
        string='Lease Agreements',
    )
    paid_amount = fields.Float(
        string='paid_amount',
        compute='_compute_paid_amount',
        compute_sudo=True,
    )
    property_type = fields.Selection([
            ('apartment', 'Apartment'),
            ('house', 'House'),
            ('villa', 'Villa'),
            ('commercial', 'Commercial'),
        ], string='Property Type', required=True)

    @api.depends('lease_ids.state','lease_ids.monthly_rent','lease_ids.deposit_paid')
    def _compute_paid_amount(self):
        for tenant in self:
            active_leases = tenant.lease_ids.filtered(lambda lease: lease.state not in('expired','canceled'))
            tenant.paid_amount = sum(
                lease.monthly_rent
                for lease in active_leases
                # for lease in tenant.lease_ids
                # if lease.state == 'active'
            )

    @api.onchange('property_type')
    def _onchange_property_type(self):
        for tenant in self:
            
            if tenant.property_type:
                property_type = dict(
                    tenant._fields['property_type'].selection
                ).get(tenant.property_type, tenant.property_type)
                tenant.notes = f'Property type is {property_type}'
    
    @api.model
    def create(self, vals):
        """Override create to calculate age based on date_of_birth"""
        if 'date_of_birth' in vals:
            data_of_birth = fields.Date.from_string(vals['date_of_birth'])
            today = fields.Date.today()
            age = today.year - data_of_birth.year 
            vals['age'] = age
        return super(Tenant, self).create(vals) 
    def write(self, vals):
        """Override write to recalculate age if date_of_birth is updated"""
        if 'date_of_birth' in vals:
            data_of_birth = fields.Date.from_string(vals['date_of_birth'])
            today = fields.Date.today()
            if data_of_birth > today:
                raise UserError("Date of birth cannot be in the future.")
            age = today.year - data_of_birth.year 
            vals['age'] = age
        return super(Tenant, self).write(vals)
    
    # def get_tenant_Name(self):
    #     """Get tenant name""" 
    #     for record in self:
    #         if record.active:
    #             record.write({'notes': 'Is active '})
                
    #         else:
    #             record.write({'notes': record.name})
    def get_tenant_Name(self):
            if not self.env.user.has_group('real__estate.group_tenant_manager'):
                raise AccessError("Only Tenant Managers can mark Tenants as available.")
            for record in self:
                record.write({'available': True})
            
    def copy(self,default=None):
        self.ensure_one()

        if self.property_type == 'villa':
            raise UserError(
                "Cannot duplicate tenant with property type 'villa'."
            )

        default = dict(default or {})
        default['notes'] = "Is not villa"

        return super().copy(default)
