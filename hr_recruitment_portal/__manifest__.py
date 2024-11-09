# -*- coding: utf-8 -*-
{
    'name': "Hr Recruitment Portal",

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
    'depends': ['base','portal','hr_recruitment','applicant_salary_details','web','hr_recruitment_survey','calendar'],
    'assets': {
        'web.assets_frontend': [
            '/hr_recruitment_portal/static/src/scss/app_portal.scss',
            '/hr_recruitment_portal/static/src/js/app_portal_sidebar.js',
        ],

    },

    # always loaded
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'reports/job_offer.xml',
        'data/mail_template_data.xml',
        'data/rejected_mail_template.xml',
        'data/hired_mail_template.xml',
        'data/mail_template_applicant_refuse.xml',
        'data/first_interview_request_email.xml',
        'data/second_interview_request_email.xml',
        'data/accept_mail_template.xml',
        'data/declare_after_stage.xml',
        'data/it_mail_template.xml',
        'data/department_manager_mail_template.xml',
        'data/work_policy_nda_mail_template.xml',
        'data/job_stages.xml',
        'views/views.xml',
        'views/res_config_settings.xml',
        'views/templates.xml',
        'views/calendar.xml',

        # 'views/my_portal_templete.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
