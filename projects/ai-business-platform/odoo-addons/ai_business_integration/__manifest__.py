{
    'name': 'AI Business Integration',
    'version': '18.0.1.0.0',
    'category': 'Accounting/Accounting',
    'summary': 'Connector to the AI Business Management Platform (invoice extraction, document sync)',
    'description': """
Connector between Odoo and the external AI service (FastAPI).

* AI extraction of vendor bills: asynchronous, human review wizard, draft bills only.
* Signed webhook and cron polling for extraction results.
* Audit log of every call to the AI service.
* Outbox for attachment synchronisation (knowledge base).
""",
    'author': 'AI Business Platform',
    'license': 'LGPL-3',
    'depends': ['account', 'sale_management', 'stock', 'mail'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/ir_config_parameter.xml',
        'data/ir_cron.xml',
        'views/ai_execution_views.xml',
        'wizard/ai_extraction_wizard_views.xml',
        'views/account_move_views.xml',
        'views/sale_order_views.xml',
        'views/res_config_settings_views.xml',
    ],
    'installable': True,
    'application': False,
}
