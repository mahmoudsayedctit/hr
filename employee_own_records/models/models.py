# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class employee_own_records(models.Model):
#     _name = 'employee_own_records.employee_own_records'
#     _description = 'employee_own_records.employee_own_records'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100
