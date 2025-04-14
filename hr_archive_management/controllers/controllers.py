# -*- coding: utf-8 -*-
# from odoo import http


# class HrArchiveManagment(http.Controller):
#     @http.route('/hr_archive_managment/hr_archive_managment', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/hr_archive_managment/hr_archive_managment/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('hr_archive_managment.listing', {
#             'root': '/hr_archive_managment/hr_archive_managment',
#             'objects': http.request.env['hr_archive_managment.hr_archive_managment'].search([]),
#         })

#     @http.route('/hr_archive_managment/hr_archive_managment/objects/<model("hr_archive_managment.hr_archive_managment"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('hr_archive_managment.object', {
#             'object': obj
#         })

