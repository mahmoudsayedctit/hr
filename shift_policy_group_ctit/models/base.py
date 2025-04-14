from lxml import etree
from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import json


class Base(models.AbstractModel):
    _inherit = 'base'

    def action_get_attendance(self):
        action = self.env.ref('shift_policy_group_ctit.action_get_att_data').read()[0]
        return action


    @api.model
    def fields_view_get(self, view_id=None, view_type='tree', toolbar=False, submenu=False):
        res = super(Base, self).fields_view_get(view_id=view_id, view_type=view_type, toolbar=toolbar, submenu=submenu)
        doc = etree.XML(res['arch'])
        if 'shift_att_report_line' in self:
            if view_type == 'tree':
                for node in doc.xpath("//tree"):
                    node.set('js_class', 'add_shift_wizard_button')
            res['arch'] = etree.tostring(doc)
        return res

    # @api.model
    # def fields_view_get(self, view_id=None, view_type='tree', toolbar=False, submenu=False):
    #     res = super(Base, self).fields_view_get(view_id=view_id, view_type=view_type, toolbar=toolbar, submenu=submenu)
    #     doc = etree.XML(res['arch'])
    #     if 'att_report_line' in self:
    #         if view_type == 'tree':
    #             header = doc.find('header')
    #             if header is None:
    #                 header = etree.Element('header')
    #                 doc.insert(0, header)
    #             wizard_button_attributes = {
    #                 'name': 'action_get_attendance',
    #                 'type': 'object',
    #                 'string': 'Get Attendance Data',
    #                 'class': 'oe_highlight',
    #             }
    #             wizard_button = etree.Element('button', wizard_button_attributes)
    #             header.append(wizard_button)
    #         res['arch'] = etree.tostring(doc)
    #     return res
