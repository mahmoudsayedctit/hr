# -*- coding: utf-8 -*-
# from odoo import http


# class IncludeWeekendInHolidays(http.Controller):
#     @http.route('/include_weekend_in_holidays/include_weekend_in_holidays', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/include_weekend_in_holidays/include_weekend_in_holidays/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('include_weekend_in_holidays.listing', {
#             'root': '/include_weekend_in_holidays/include_weekend_in_holidays',
#             'objects': http.request.env['include_weekend_in_holidays.include_weekend_in_holidays'].search([]),
#         })

#     @http.route('/include_weekend_in_holidays/include_weekend_in_holidays/objects/<model("include_weekend_in_holidays.include_weekend_in_holidays"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('include_weekend_in_holidays.object', {
#             'object': obj
#         })
