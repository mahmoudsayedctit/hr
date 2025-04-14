# -*- coding: utf-8 -*-
# from odoo import http


# class ApplicantSalaryDetails(http.Controller):
#     @http.route('/applicant_salary_details/applicant_salary_details', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/applicant_salary_details/applicant_salary_details/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('applicant_salary_details.listing', {
#             'root': '/applicant_salary_details/applicant_salary_details',
#             'objects': http.request.env['applicant_salary_details.applicant_salary_details'].search([]),
#         })

#     @http.route('/applicant_salary_details/applicant_salary_details/objects/<model("applicant_salary_details.applicant_salary_details"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('applicant_salary_details.object', {
#             'object': obj
#         })
