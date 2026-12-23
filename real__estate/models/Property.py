from odoo import _, api, fields, models
from odoo.exceptions import AccessError
from odoo.exceptions import ValidationError

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'

    external_id=fields.Char( )
    name = fields.Char(string='Property Name', required=True, index=True)
    image_1920 = fields.Image(string='Property Image', max_width=1920, max_height=1920)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    bathrooms=fields.Integer()
    available_from=fields.Date(string="date")
    deposit_required=fields.Integer()
    available = fields.Boolean(string='Available', default=True, index=True)
    square_feet = fields.Float(string='Square Feet')
    square_meters = fields.Float(string='Square Meters')
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id,
    )
    agent_id = fields.Many2one('res.users', string='Agent')
    lease_count = fields.Integer(compute='_compute_lease_count')
    lease_ids = fields.One2many(
        'real_estate.lease',
        'property_id',
        string='Lease Agreements',
        readonly = True
    )
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)
    # def mark_as_available(self):
    #     """Mark property as available"""
    #     for record in self:
    #         record.write({'available': True,'description':record.name})
    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_property_summary').report_action(self)
    def mark_as_available(self):

        # if not self.env.user.has_group('real__estate.group_property_manager'):
        #     raise AccessError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True})
    def action_available(self):
         for record in self:
            record.write({'available': True})

    def mark_as_not_available(self):
        """Mark property as not available"""
        for record in self:
            record.write({'available': False,'description':'not available'})

    def get_available_property(self):
        """Get available property name"""
        available_properties = self.search([('available', '=', True)])
        print("Available Properties:", available_properties.mapped('name'))
        # for record in self:
        #     if record.available:
        self.write({'description': available_properties.mapped('name')})


    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'price': False,

        })
        return super().copy(default)



    @api.depends('lease_ids')
    def _compute_lease_count(self):
        for rec in self:
            rec.lease_count = len(rec.lease_ids)

    def action_view_leases(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Leases',
            'res_model': 'real_estate.lease',
            'view_mode': 'tree,form',
            'domain': [('property_id', '=', self.id)],
            'context': {'default_property_id': self.id},
        }

    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref(
            'real__estate.action_report_property_summary'
        ).report_action(self)
    # === VALIDATION ===
    # @api.constrains('bedrooms', 'price','available_from')
    # def _check_dates(self):
    #     """Ensure end date is after start date"""
    #     for record in self:
    #         if record.start_date and record.end_date:
    #             if record.end_date <= record.start_date:
    #                 raise ValidationError("End date must be after start date")
    
    
    @api.constrains("bedrooms")
    def _check_property_constraints(self):
        for record in self:
            if  record.bedrooms < 5:
                raise ValidationError(_("Number of bedrooms must be at least 5."))
    @api.constrains("price")
    def _check_property_constraints(self):
        for record in self:
            if record.price <= 0:
                raise ValidationError(_("Price cannot be less than 0."))
    @api.constrains("available_from")
    def _check_property_constraints(self):
        today=fields.Date.today()
        for record in self:
            if record.available_from and record.available_from < today :
                raise ValidationError(_("Available cannot be less than today."))
            
