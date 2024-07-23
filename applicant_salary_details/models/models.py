# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class applicant_salary_details(models.Model):
#     _name = 'applicant_salary_details.applicant_salary_details'
#     _description = 'applicant_salary_details.applicant_salary_details'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100
