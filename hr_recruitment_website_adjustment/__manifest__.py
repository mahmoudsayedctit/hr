# -*- coding: utf-8 -*-
{
    'name': "hr_recruitment_website_adjustment",

    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

    'description': """
        Long description of module's purpose
    """,

    'author': "My Company",
    'website': "http://www.yourcompany.com",
    'license': 'LGPL-3',

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'website_hr_recruitment'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/views.xml',
        'views/hr_job.xml',
        'views/templates.xml',
        'views/hr_recruitment_temps.xml',
    ],
    'assets': {
        # 'website.assets_editor': [
        #     'hr_recruitment_website_adjustment/static/src/js/**/*',
        # ],
        'website.assets_wysiwyg': [
            'hr_recruitment_website_adjustment/static/src/js/**/*',
        ],

    },
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
