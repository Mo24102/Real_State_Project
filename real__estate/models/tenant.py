from odoo import models, fields, api, models
from odoo.exceptions import UserError
from odoo.exceptions import AccessError
from odoo.exceptions import ValidationError

class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True, tracking=True)
    external_id=fields.Char( )
    email = fields.Char(string='Email', required=True, index=True, tracking=True)
    phone = fields.Char(string='Phone ' , required=True)
    mobile = fields.Char(string='Mobile Number')
    city = fields.Char(string='City')
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True)
    date_of_birth = fields.Date(string='Date of Birth',tracking=True)
    age = fields.Integer(string='Age',tracking=True)
    notes = fields.Text(string='Notes')
    active = fields.Boolean(string='Active', default=True)
    lease_count = fields.Integer(compute='_compute_lease_count')
    user_id = fields.Many2one('res.users', string='Related User', index=True)
    lease_ids = fields.One2many(
        'real_estate.lease',
        'tenant_id',
        string='Lease Agreements',
    )
    preferd_payment_method_id = fields.Many2one(
        'real_estate.payment.method',
        string=' preferd Payment Method',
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
    def action_print_tenant_summary(self):
        self.ensure_one()
        return self.env.ref('real__estate.action_report_tenant_summary').report_action(self)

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
            tenant.notes = tenant.property_type
            # if tenant.property_type:
            #     property_type = dict(
            #         tenant._fields['property_type'].selection
            #     ).get(tenant.property_type, tenant.property_type)
            #     tenant.notes = f'Property type is {property_type}'

    @api.model_create_multi
    def create(self, vals_list):
        """Override create to calculate age based on date_of_birth"""
        today = fields.Date.today()
        for vals in vals_list:
            if vals.get('date_of_birth'):
                date_of_birth = fields.Date.to_date(vals['date_of_birth'])
                
                if date_of_birth > today:
                    raise UserError("Date of birth cannot be in the future.")
                vals['age'] = today.year - date_of_birth.year
                
        return super().create(vals_list)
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







    @api.depends('lease_ids')
    def _compute_lease_count(self):
        data = self.env['real_estate.lease']._read_group(
            [('tenant_id', 'in', self.ids)],
            ['tenant_id'], ['__count'],
        )
        mapped = {tenant.id: count for tenant, count in data}
        for rec in self:
            rec.lease_count = mapped.get(rec.id, 0)


    def action_view_leases(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id(
            'real__estate.action_real_estate_lease')
        action['domain'] = [('tenant_id', '=', self.id)]
        action['context'] = {'default_tenant_id': self.id}
        return action
    
    # _sql_constraints = [
    #     ('email_unique', 'UNIQUE(email)', 'Email must be unique! This email is already registered.'),
    # ]
    
    @api.constrains("age")
    def _check_age(self):
        for record in self:
            if record.age and record.age < 20:
                raise ValidationError(_("Age must be at least 20."))