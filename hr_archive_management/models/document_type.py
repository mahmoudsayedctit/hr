from odoo import fields, models, api,_


class ArchiveDocumentType(models.Model):
    _name = 'archive.document.type'
    _description = 'Document Type'

    name = fields.Char(required=True)
    report_id = fields.Many2one('ir.actions.report',string='Print Out', required=True, domain="[('model','=','outgoing.request')]")
    allowed_department_ids = fields.Many2many('hr.department', string='Allowed Departments')


