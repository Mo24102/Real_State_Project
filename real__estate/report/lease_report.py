from odoo import api, models


class LeaseReport(models.AbstractModel):
    _name = 'report.real__estate.report_lease_summary'
    _description = 'Lease Maintenance and Payment Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        leases = self.env['real_estate.lease'].browse(docids)
        return {
            'doc_ids': docids,
            'doc_model': 'real_estate.lease',
            'docs': leases,
        }