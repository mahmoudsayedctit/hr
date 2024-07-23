# -*- coding: utf-8 -*-
# from odoo import http


# class EmployeeGosi(http.Controller):
#     @http.route('/employee_gosi/employee_gosi', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/employee_gosi/employee_gosi/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('employee_gosi.listing', {
#             'root': '/employee_gosi/employee_gosi',
#             'objects': http.request.env['employee_gosi.employee_gosi'].search([]),
#         })

#     @http.route('/employee_gosi/employee_gosi/objects/<model("employee_gosi.employee_gosi"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('employee_gosi.object', {
#             'object': obj
#         })
