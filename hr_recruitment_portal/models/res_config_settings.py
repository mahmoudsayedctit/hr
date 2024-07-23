# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models, api


class ResConfigSettings(models.TransientModel):
    _inherit = ['res.config.settings']

    it_department_email = fields.Char(string='It Department Email')
    hr_department_email = fields.Char(string='Hr Department Email')

    email_fields = ['it_department_email', 'hr_department_email']

    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        IrDefault = self.env['ir.default'].sudo()
        res.update({
            f: IrDefault._get('res.config.settings', f) for f in self.email_fields
        })
        return res

    def set_values(self):
        super(ResConfigSettings, self).set_values()
        IrDefault = self.env['ir.default'].sudo()
        for f in self.email_fields:
            IrDefault.set('res.config.settings', f, self[f])
        return True
