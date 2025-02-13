# -*- coding: utf-8 -*-
{
    'name': "Policy Group CTIT",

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
    'category': 'hr',
    'version': '17.0',

    # any module necessary for this one to work correctly
    'depends': ['base', 'hr', 'hr_payroll', 'hr_attendance', 'hr_holidays', 'mail'],

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/data.xml',
        'views/late_policy.xml',
        'views/absent_policy_view.xml',
        'views/penalties_policy_view.xml',
        'views/penalties_deduction_view.xml',
        'views/overtime_working_days.xml',
        'views/overtime_days_off.xml',
        'views/overtime_request.xml',
        'views/hr_contract.xml',
        'views/hr_payslip.xml',
        'views/attendance_report.xml',
        'views/views.xml',
        'views/templates.xml',
        'views/check_out_policy.xml',
        # 'views/shift_working_time.xml',
    ],
    'assets': {
        'web.assets_backend': [
            '/policy_group_ctit_1/static/src/scss/style.scss',
            '/policy_group_ctit_1/static/src/js/add_wiz_button.js',
            'policy_group_ctit_1/static/src/js/wiz_button_view.js',
            'policy_group_ctit_1/static/src/xml/tree_button.xml',

        ],
    },

    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
