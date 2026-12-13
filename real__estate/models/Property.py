from odoo import models, fields, api
from odoo.exceptions import AccessError

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True)
    square_feet = fields.Float(string='Square Feet')
    square_meters = fields.Float(string='Square Meters')
    agent_id = fields.Many2one('res.users', string='Agent')
    lease_ids = fields.One2many(
        'real_estate.lease',
        'property_id',
        string='Lease Agreements',
    )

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
    def mark_as_available(self):
        """Mark property as available"""
        if not self.env.user.has_group('real__estate.group_property_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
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