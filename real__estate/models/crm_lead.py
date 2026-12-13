
from odoo import models, fields
from odoo.exceptions import UserError
from odoo.addons.crm.populate.crm_lead import CrmLead

class Crm(models.Model):
    _inherit = 'crm.lead'

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type')
    is_tenant_created = fields.Boolean(string='Is Tenant', default=False)

    phone = fields.Char()
    
    def toggle_active(self):
        res = super().toggle_active()
        for rec in self:
            rec.write({'description': 'restored'})
        return res  
    
    def create_tenant(self):
        tenant = self.env['real_estate.tenant'].create({
            'name': self.name,
            'property_type': self.property_type,
            'email': self.email_from,
            'phone': self.phone,
        })
        #self.write({'is_tenant_created': True})
        self.is_tenant_created = True
        print("tenant:", tenant.id)
        return tenant
    def write(self, vals):        
        if vals.get('expected_revenue') > 5000:
            vals['description'] = f"Expected Revenue: {vals['expected_revenue']}"
        else:
            raise UserError("Expected Revenue must be greater than 5000")
        print("self.expected_revenue:", self.expected_revenue)
        print("vals.expected_revenue:", vals.get('expected_revenue'))
        return super(Crm, self).write(vals)
           
    