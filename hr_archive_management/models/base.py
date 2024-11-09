from lxml import etree
from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import json


class Base(models.AbstractModel):
    _inherit = 'base'


    @api.model
    def _get_view(self, view_id=None, view_type='form', **options):
        arch, view = super()._get_view(view_id, view_type, **options)
        if self._name in ('outgoing.request','incoming.request'):
            if view_type == 'tree':
                requests = self.env[self._name].sudo().search([])
                for rec in requests:
                    rec._get_allowed_users()
                    rec._onchange_allowed_users()
        return arch, view

