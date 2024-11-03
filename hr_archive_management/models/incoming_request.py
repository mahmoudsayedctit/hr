from odoo import fields, models, api, _
from odoo.exceptions import ValidationError, UserError
import base64


class IncomingRequest(models.Model):
    _name = 'incoming.request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Incoming Request'
    _order = 'id desc'

    name = fields.Char('Sequence',readonly=True, tracking=True)
    outgoing_request_id = fields.Many2one('outgoing.request', string='Outgoing Request')
    request_from = fields.Many2one('hr.department', string='From', tracking=True, required=True, readonly=True)
    request_to = fields.Many2one('hr.department', string='To', readonly=True, tracking=True, required=True)
    assign_to = fields.Many2one('hr.department', string='Assign To', tracking=True)
    document_type_id = fields.Many2one('archive.document.type', string='Document Type',readonly=True, tracking=True)
    subject = fields.Char('Subject', tracking=True, required=True, readonly=True)
    outgoing_num = fields.Char('Outgoing No.', tracking=True, readonly=True)
    incoming_num = fields.Char('Incoming No.', tracking=True, readonly=True)
    description = fields.Html('Description', tracking=True, required=True, readonly=True)
    outgoing_count = fields.Integer(compute='_get_outgoing_request_count')
    allowed_users = fields.Many2many('res.users', compute='_get_allowed_users')
    users_ids = fields.Many2many('res.users','allowed_incoming_users_rel', readonly=True)
    state = fields.Selection(
        string='State',
        selection=[('draft', 'Draft'),
                   ('receive', 'Received'),
                   ('assign', 'Assigned To'),
                   ('approve', 'Approved'),
                   ('cancel', 'Canceled'),
                   ],
        default='draft', tracking=True, )

    @api.onchange('request_to','allowed_users')
    def _onchange_allowed_users(self):
        for rec in self:
            rec.users_ids = rec.allowed_users.ids or False

    @api.depends('request_to')
    def _get_allowed_users(self):
        for rec in self:
            rec.allowed_users = False
            allowed_users = []
            if rec.request_to:
                if rec.request_to.allowed_emp == 'all':
                    allowed_emp = self.env['hr.employee'].search([('department_id','=',rec.request_to.id)])
                    allowed_users = allowed_emp.mapped('user_id')
                else:
                    allowed_users = rec.request_to.employee_ids.mapped('user_id')
            if allowed_users:
                rec.allowed_users = allowed_users.ids
                rec.users_ids = rec.allowed_users.ids or False
            print('allowed_users',allowed_users)

    def action_receive(self):
        for rec in self:
            res_id = rec.outgoing_request_id.id
            res_name = rec.name
            folder_id = rec.request_to.incoming_ws_id
            if not folder_id:
                raise UserError(_('Please Add Incoming Workspace On %s Department.') % rec.request_to.name)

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

            rec.state = 'receive'

    def action_approve(self):
        for rec in self:
            rec.state = 'approve'

    def action_assign(self):
        for rec in self:
            if not rec.assign_to:
                raise ValidationError(_("Please Choose Department To Assign To"))
            vals = {
                'request_from': rec.request_to.id,
                'request_to': [[6, False, [rec.assign_to.id]]],
                'subject': rec.subject,
                'description': rec.description,
                'state': 'draft',
                'document_type_id': rec.document_type_id.id,
                'incoming_request_id': rec.id,
            }
            outgoing_request_id = self.env['outgoing.request'].create(vals)
            rec.state = 'assign'
            return {
                'name': _("Outgoing Request"),
                'type': 'ir.actions.act_window',
                'res_model': 'outgoing.request',
                'view_mode': 'form',
                'res_id': outgoing_request_id.id,
            }

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'

    @api.model
    def create(self, vals_list):
        request_to = 'request_to' in vals_list and self.env['hr.department'].browse(vals_list['request_to'])
        if request_to:
            request_to.get_incoming_seq()
            vals_list['incoming_num'] = request_to.incoming_sequence_id.next_by_id()
            request_to.incoming_num = vals_list['incoming_num']
        else:
            raise ValidationError(_("Please define a Incoming sequence on your Department"))
        vals_list['name'] = self.env['ir.sequence'].next_by_code('incoming.request.seq')
        return super(IncomingRequest, self).create(vals_list)

    def _get_outgoing_request_count(self):
        for rec in self:
            outgoing_ids = self.env['outgoing.request'].search([('id','=',rec.outgoing_request_id.id)])
            if outgoing_ids:
                rec.outgoing_count = len(outgoing_ids)
            else:
                rec.outgoing_count = 0

    def action_view_outgoing_requests(self):
        for rec in self:
            outgoing_ids = self.env['outgoing.request'].search([('id','=',rec.outgoing_request_id.id)])
            return {
                'type': 'ir.actions.act_window',
                'name': _('Outgoing Requests'),
                'res_model': 'outgoing.request',
                'view_mode': 'tree,form',
                'domain': [('id', 'in', outgoing_ids.ids)],
            }