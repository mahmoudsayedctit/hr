from lxml import etree
from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import json


class Base(models.AbstractModel):
    _inherit = 'base'

    def action_get_attendance(self):
        action = self.env.ref('policy_group_ctit_1.action_get_att_data').read()[0]
        return action


    @api.model
    def fields_view_get(self, view_id=None, view_type='tree', toolbar=False, submenu=False):
        res = super(Base, self).fields_view_get(view_id=view_id, view_type=view_type, toolbar=toolbar, submenu=submenu)
        doc = etree.XML(res['arch'])
        if 'att_report_line' in self:
            if view_type == 'tree':
                for node in doc.xpath("//tree"):
                    node.set('js_class', 'wiz_create_button')
            res['arch'] = etree.tostring(doc)
        return res

