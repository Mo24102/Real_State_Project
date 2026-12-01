from odoo import models, fields, api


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
    available2 = fields.Boolean(string='Available', default=True, index=True) 
    available3 = fields.Boolean(string='Available', default=True, index=True) 
    
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True)