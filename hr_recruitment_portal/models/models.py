# -*- coding: utf-8 -*-

from odoo import fields, models, api


class HrDepartment(models.Model):
    _inherit = 'hr.department'

    email = fields.Char('Email')
    name = fields.Char(translate=True)