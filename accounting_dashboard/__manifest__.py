{
    'name': 'Accounting Dashboard',
    'version': '17.0.1.0.0',
    'category': 'Accounting',
    'summary': 'Custom Accounting Dashboard for Odoo 17',

    'description': """
        Custom Accounting Dashboard
        - Financial KPIs
        - Revenue and Expenses
        - Customer Receivables
        - Vendor Payables
        - Financial Charts
    """,

    'author': 'Mohamed Asran',
    'license': 'LGPL-3',

    'depends': [
        'base',
        'web',
        'account',
    ],

    'data': [
        'views/dashboard_views.xml',
    ],

    'assets': {
        'web.assets_backend': [
            'accounting_dashboard/static/src/js/dashboard.js',
            'accounting_dashboard/static/src/xml/dashboard.xml',
            'accounting_dashboard/static/src/css/dashboard.css',
        ],
    },

    'installable': True,
    'application': True,
}