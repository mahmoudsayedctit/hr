# -*- coding: utf-8 -*-
# from odoo import http


# class EmployeeOwnRecords(http.Controller):
#     @http.route('/employee_own_records/employee_own_records', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/employee_own_records/employee_own_records/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('employee_own_records.listing', {
#             'root': '/employee_own_records/employee_own_records',
#             'objects': http.request.env['employee_own_records.employee_own_records'].search([]),
#         })

#     @http.route('/employee_own_records/employee_own_records/objects/<model("employee_own_records.employee_own_records"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('employee_own_records.object', {
#             'object': obj
#         })
