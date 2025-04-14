# -*- coding: utf-8 -*-
# from odoo import http


# class PolicyGroupCtit(http.Controller):
#     @http.route('/policy_group_ctit/policy_group_ctit', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/policy_group_ctit/policy_group_ctit/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('policy_group_ctit.listing', {
#             'root': '/policy_group_ctit/policy_group_ctit',
#             'objects': http.request.env['policy_group_ctit.policy_group_ctit'].search([]),
#         })

#     @http.route('/policy_group_ctit/policy_group_ctit/objects/<model("policy_group_ctit.policy_group_ctit"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('policy_group_ctit.object', {
#             'object': obj
#         })
