# -*- coding: utf-8 -*-
# from odoo import http


# class HrRecruitmentWebsiteAdjustment(http.Controller):
#     @http.route('/hr_recruitment_website_adjustment/hr_recruitment_website_adjustment', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/hr_recruitment_website_adjustment/hr_recruitment_website_adjustment/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('hr_recruitment_website_adjustment.listing', {
#             'root': '/hr_recruitment_website_adjustment/hr_recruitment_website_adjustment',
#             'objects': http.request.env['hr_recruitment_website_adjustment.hr_recruitment_website_adjustment'].search([]),
#         })

#     @http.route('/hr_recruitment_website_adjustment/hr_recruitment_website_adjustment/objects/<model("hr_recruitment_website_adjustment.hr_recruitment_website_adjustment"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('hr_recruitment_website_adjustment.object', {
#             'object': obj
#         })
