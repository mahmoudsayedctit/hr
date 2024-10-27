from odoo import fields, models, api,_


class OutgoingRequest(models.Model):
    _name = 'outgoing.request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Outgoing Request'

    name = fields.Char(readonly=True,tracking=True)
    request_from = fields.Many2one('hr.department',string='From',tracking=True,required=True)
    document_type_id = fields.Many2one('archive.document.type',string='Document Type',tracking=True,required=True)
    request_to = fields.Many2many('hr.department','request_to_rel', string='To',tracking=True,required=True)
    request_cc = fields.Many2many('hr.department','request_cc_rel', string='CC',tracking=True)
    subject = fields.Char('Subject',tracking=True,required=True)
    doc_num = fields.Char('Doc No.',tracking=True,readonly=True)
    description = fields.Html('Description',tracking=True,required=True)
    state = fields.Selection(
        string='State',
        selection=[('draft', 'Draft'),
                   ('sent', 'Sent'),
                   ('cancel', 'Canceled'),
                   ],
        default='draft',tracking=True, )

    def action_sent(self):
        for rec in self:
            rec.state = 'sent'

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'

