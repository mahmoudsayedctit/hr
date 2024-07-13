# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class include_weekend_in_holidays(models.Model):
#     _name = 'include_weekend_in_holidays.include_weekend_in_holidays'
#     _description = 'include_weekend_in_holidays.include_weekend_in_holidays'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100
