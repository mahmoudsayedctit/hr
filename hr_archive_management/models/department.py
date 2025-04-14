from odoo import fields, models, api,_


class HrDepartment(models.Model):
    _inherit = 'hr.department'

    outgoing_num = fields.Char('Outgoing Serial No.', tracking=True, readonly=True)
    incoming_num = fields.Char('Incoming Serial No.', tracking=True, readonly=True)
    allowed_emp = fields.Selection(
        string='Allowed Employees',
        selection=[('all', 'All Employees'),
                   ('select', 'Selected Employees'),
                   ], default='all')
    employee_ids = fields.Many2many('hr.employee', string='Selected Employees', domain="[('department_id','=',id),('user_id','!=',False)]")
    incoming_ws_id = fields.Many2one('documents.folder', string='Incoming Workspace')
    outgoing_ws_id = fields.Many2one('documents.folder', string='Outgoing Workspace')
    outgoing_sequence_id = fields.Many2one('ir.sequence', 'Outgoing Sequence', copy=False, check_company=True)
    incoming_sequence_id = fields.Many2one('ir.sequence', 'Incoming Sequence', copy=False, check_company=True)
    outgoing_docs_count = fields.Integer(compute='_get_outgoing_docs_count')
    incoming_docs_count = fields.Integer(compute='_get_incoming_docs_count')

    def get_outgoing_seq(self):
        for rec in self:
            outgoing_vals = {
                'name': 'Out ' + rec.name,
                'padding': 4,
                'prefix': 'OUT-',
                'use_date_range': True,
            }
            if rec.outgoing_sequence_id:
                rec.outgoing_sequence_id.update(outgoing_vals)
            else:
                outgoing_sequence = self.env['ir.sequence'].create(outgoing_vals)
                rec.outgoing_sequence_id = outgoing_sequence.id


    def get_incoming_seq(self):
        for rec in self:
            incoming_vals = {
                'name': 'In ' + rec.name,
                'padding': 4,
                'prefix': 'IN-',
                'use_date_range': True,
            }
            if rec.incoming_sequence_id:
                rec.incoming_sequence_id.update(incoming_vals)
            else:
                incoming_sequence = self.env['ir.sequence'].create(incoming_vals)
                rec.incoming_sequence_id = incoming_sequence.id

    def _get_outgoing_docs_count(self):
        for rec in self:
            outgoing_doc_ids = self.env['documents.document'].search([('folder_id','=',rec.outgoing_ws_id.id)])
            if outgoing_doc_ids:
                rec.outgoing_docs_count = len(outgoing_doc_ids)
            else:
                rec.outgoing_docs_count = 0

    def action_view_outgoing_documents(self):
        for rec in self:
            outgoing_doc_ids = self.env['documents.document'].search([('folder_id','=',rec.outgoing_ws_id.id)])
            folder_ids = outgoing_doc_ids.mapped('folder_id')
            print('folder_ids',folder_ids)
            return {
                'type': 'ir.actions.act_window',
                'name': _('Outgoing Documents'),
                'res_model': 'documents.document',
                'view_mode': 'kanban,tree',
                'domain': [('folder_id', '=', folder_ids.ids)],
            }

    def _get_incoming_docs_count(self):
        for rec in self:
            incoming_doc_ids = self.env['documents.document'].search([('folder_id','=',rec.incoming_ws_id.id)])
            if incoming_doc_ids:
                rec.incoming_docs_count = len(incoming_doc_ids)
            else:
                rec.incoming_docs_count = 0

    def action_view_incoming_documents(self):
        for rec in self:
            incoming_doc_ids = self.env['documents.document'].search([('folder_id','=',rec.incoming_ws_id.id)])
            folder_ids = incoming_doc_ids.mapped('folder_id')
            print('folder_ids',folder_ids)
            return {
                'type': 'ir.actions.act_window',
                'name': _('Incoming Documents'),
                'res_model': 'documents.document',
                'view_mode': 'kanban,tree',
                'domain': [('folder_id', '=', folder_ids.ids)],
            }

