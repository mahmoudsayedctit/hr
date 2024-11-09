from odoo import fields, models, api, _
from odoo.exceptions import ValidationError, UserError
import base64


class OutgoingRequest(models.Model):
    _name = 'outgoing.request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Outgoing Request'
    _order = 'id desc'

    name = fields.Char('Sequence', readonly=True, tracking=True)
    request_from = fields.Many2one('hr.department', string='From', tracking=True, required=True)
    incoming_request_id = fields.Many2one('incoming.request', string='Incoming Request')
    document_type_id = fields.Many2one('archive.document.type', string='Document Type',domain="['|',('allowed_department_ids','in',[request_from,False]),('allowed_department_ids','=',False)]", tracking=True, required=True)
    request_to = fields.Many2many('hr.department', 'request_to_rel', string='To', tracking=True, required=True)
    request_cc = fields.Many2many('hr.department', 'request_cc_rel', string='CC', tracking=True)
    subject = fields.Char('Subject', tracking=True, required=True)
    doc_num = fields.Char('Doc No.', tracking=True, readonly=True)
    description = fields.Html('Description', tracking=True, required=True)
    incoming_count = fields.Integer(compute='_get_incoming_request_count')
    allowed_users = fields.Many2many('res.users', compute='_get_allowed_users')
    users_ids = fields.Many2many('res.users','allowed_outgoing_users_rel', readonly=True)
    state = fields.Selection(
        string='State',
        selection=[('draft', 'Draft'),
                   ('sent', 'Sent'),
                   ('cancel', 'Canceled'),
                   ],
        default='draft', tracking=True, )

    @api.onchange('request_from','allowed_users')
    def _onchange_allowed_users(self):
        for rec in self:
            rec.users_ids = rec.allowed_users.ids or False

    @api.depends('request_from')
    def _get_allowed_users(self):
        for rec in self:
            rec.allowed_users = False
            allowed_users = []
            if rec.request_from:
                if rec.request_from.allowed_emp == 'all':
                    allowed_emp = self.env['hr.employee'].search([('department_id','=',rec.request_from.id)])
                    allowed_users = allowed_emp.mapped('user_id')
                else:
                    allowed_users = rec.request_from.employee_ids.mapped('user_id')
            if allowed_users:
                rec.allowed_users = allowed_users.ids
                rec.users_ids = rec.allowed_users.ids or False
            print('allowed_users',allowed_users)

    @api.model
    def default_get(self, default_fields):
        res = super(OutgoingRequest, self).default_get(default_fields)
        request_from = False
        if self.env.user.department_id:
            request_from = self.env.user.department_id.id
        res.update({
            'request_from' : request_from
        })
        return res


    def action_sent(self):
        incoming_request = self.env['incoming.request']
        for rec in self:
            rec.request_from.get_outgoing_seq()
            outgoing_sequence_id = rec.request_from.outgoing_sequence_id
            if outgoing_sequence_id:
                rec.doc_num = outgoing_sequence_id.next_by_id()
                rec.request_from.outgoing_num = rec.doc_num
            else:
                raise ValidationError(_("Please define a Outgoing sequence on your Department"))
            for request in rec.request_to:
                vals = {
                    'request_from': rec.request_from.id,
                    'request_to': request.id,
                    'document_type_id': rec.document_type_id.id,
                    'subject': rec.subject,
                    'description': rec.description,
                    'state': 'draft',
                    'outgoing_num': rec.doc_num,
                    'outgoing_request_id': rec.id,
                }
                incoming_request.create(vals)
            res_id = rec.id
            res_name = rec.name
            folder_id = rec.request_from.outgoing_ws_id
            if not folder_id:
                raise UserError(_('Please Add Outgoing Workspace On %s Department.') % rec.request_from.name)

            report = rec.document_type_id.report_id
            if report.report_type not in ['qweb-html', 'qweb-pdf']:
                raise UserError(_('Unsupported report type %s found.') % report.report_type)
            res, format = report._render_qweb_pdf(report.id,res_id)
            res = base64.b64encode(res)
            ext = "." + format
            if not res_name.endswith(ext):
                res_name += ext

            document_data = {
                'name': res_name,
                'datas': res,
                'folder_id': folder_id.id,
                'type': 'binary',
            }
            document = self.env['documents.document'].create(document_data)
            rec.state = 'sent'

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'

    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].next_by_code('outgoing.request.seq')
        result = super(OutgoingRequest, self).create(vals)
        return result

    def _get_incoming_request_count(self):
        for rec in self:
            incoming_ids = self.env['incoming.request'].search([('outgoing_request_id','=',rec.id)])
            if incoming_ids:
                rec.incoming_count = len(incoming_ids)
            else:
                rec.incoming_count = 0


    def action_view_incoming_requests(self):
        for rec in self:
            return {
                'type': 'ir.actions.act_window',
                'name': _('Incoming Requests'),
                'res_model': 'incoming.request',
                'view_mode': 'tree,form',
                'domain': [('outgoing_request_id', '=', rec.id)],
            }