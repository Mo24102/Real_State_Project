# bulk assign wizard:
from odoo import models, fields, api

class MaintenanceBulkAssignWizard(models.TransientModel):
    _name = 'maintenance.bulk.assign.wizard'
    _description = 'Bulk Assign Maintenance Requests'
    
    request_ids = fields.Many2many('maintenance.request', string='Requests')
    assigned_to = fields.Many2one('res.users', required=True)
    scheduled_date = fields.Date()
    
    def action_assign(self):
        self.ensure_one()
        if not self.request_ids:
            return {'type': 'ir.actions.act_window_close'}

        self.request_ids.write({
            'assigned_to': self.assigned_to.id,
            'scheduled_date': self.scheduled_date,
            'state': 'assigned',
        })

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Assignments Complete',
                'message': f'Successfully assigned {len(self.request_ids)} requests to {self.assigned_to.name}.',
                'type': 'success',
                'next': {'type': 'ir.actions.act_window_close'},
            }
        }