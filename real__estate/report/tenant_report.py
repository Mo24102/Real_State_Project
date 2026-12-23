# -*- coding: utf-8 -*-
from odoo import api, fields, models


class TenantReportSummary(models.AbstractModel):
    _name = 'report.real__estate.report_tenant_summary'
    _description = 'Tenant Summary Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        tenants = self.env['real_estate.tenant'].browse(docids)

        return {
            'doc_ids': docids,
            'doc_model': 'real_estate.tenant',
            'docs': tenants,
            'report_date': fields.Datetime.now(),
        }