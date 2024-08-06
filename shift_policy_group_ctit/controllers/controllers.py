# -*- coding: utf-8 -*-
# from odoo import http


# class PolicyGroupCtit(http.Controller):
#     @http.route('/shift_policy_group_ctit/shift_policy_group_ctit', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/shift_policy_group_ctit/shift_policy_group_ctit/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('shift_policy_group_ctit.listing', {
#             'root': '/shift_policy_group_ctit/shift_policy_group_ctit',
#             'objects': http.request.env['shift_policy_group_ctit.shift_policy_group_ctit'].search([]),
#         })

#     @http.route('/shift_policy_group_ctit/shift_policy_group_ctit/objects/<model("shift_policy_group_ctit.shift_policy_group_ctit"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('shift_policy_group_ctit.object', {
#             'object': obj
#         })
