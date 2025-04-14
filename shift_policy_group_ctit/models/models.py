# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class shift_policy_group_ctit(models.Model):
#     _name = 'shift_policy_group_ctit.shift_policy_group_ctit'
#     _description = 'shift_policy_group_ctit.shift_policy_group_ctit'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100
