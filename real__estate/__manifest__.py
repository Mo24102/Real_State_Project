# -*- coding: utf-8 -*-
{
    'name': "Real_Estate",

    #'summary': "Short (1 phrase/line) summary of the module's purpose",

    'description': """
        Real Estate Management System

        Features:
        - Property Management
        - Tenant Management
        - Lease Management
        - Property Availability
        - Lease Reference Sequence
    """,

    'author': 'Mohamed Asran',
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Real Estate',
    'summary': 'Manage Properties, Tenants and Lease Agreements',
    'version': '17.0.1.0.0',


    'license': 'LGPL-3',

    'depends': [
        'base',
        'mail',
        'crm',
        'website',
        'portal',
    ],
    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/payment_views.xml',
        'views/crm_lead_views.xml',
        'views/contact.xml',
        'views/property_views.xml',
        'views/property_templates.xml',
        'views/portal_templates.xml',
        'views/portal_templates_payment.xml',
        'views/portal_templates_maintenance.xml',
        'views/tenant_templates.xml',
        'views/website_menu_data.xml',
        'views/tenant_views.xml',
        'data/sequence.xml',
        'data/maintenance_sequence.xml',
        'wizard/maintenance_request_wizard.xml',
        'wizard/payment_Wizard.xml',
        'views/lease_views.xml',
        'views/maintenance_views.xml',
        'views/menu_views.xml',
        'report/report.xml',
        'report/property_report_templat.xml',
        'report/tenant_report_templat.xml',
        'report/lease_report_templat.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
