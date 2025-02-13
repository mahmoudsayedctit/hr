# -*- coding: utf-8 -*-
# from odoo import http


# class PolicyGroupCtit(http.Controller):
#     @http.route('/policy_group_ctit_1/policy_group_ctit_1', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/policy_group_ctit_1/policy_group_ctit_1/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('policy_group_ctit_1.listing', {
#             'root': '/policy_group_ctit_1/policy_group_ctit_1',
#             'objects': http.request.env['policy_group_ctit_1.policy_group_ctit_1'].search([]),
#         })

#     @http.route('/policy_group_ctit_1/policy_group_ctit_1/objects/<model("policy_group_ctit_1.policy_group_ctit_1"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('policy_group_ctit_1.object', {
#             'object': obj
#         })
