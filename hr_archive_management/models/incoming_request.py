from odoo import fields, models, api,_


class IncomingRequest(models.Model):
    _name = 'incoming.request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Incoming Request'

    name = fields.Char(readonly=True,tracking=True)
    request_from = fields.Many2one('hr.department',string='From',tracking=True,required=True,readonly=True)
    request_to = fields.Many2many('hr.department','incoming_request_to_rel', string='To', readonly=True, tracking=True,required=True)
    assign_to = fields.Many2many('hr.department','request_assign_to_rel', string='Assign To',tracking=True)
    subject = fields.Char('Subject',tracking=True,required=True,readonly=True)
    outgoing_num = fields.Char('Outgoing No.',tracking=True,readonly=True)
    incoming_num = fields.Char('Incoming No.',tracking=True,readonly=True)
    description = fields.Html('Description',tracking=True,required=True,readonly=True)
    state = fields.Selection(
        string='State',
        selection=[('draft', 'Draft'),
                   ('receive', 'Received'),
                   ('assign', 'Assigned To'),
                   ('cancel', 'Canceled'),
                   ],
        default='draft',tracking=True, )

    def action_receive(self):
        for rec in self:
            rec.state = 'receive'


    def action_assign(self):
        for rec in self:
            rec.state = 'assign'

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'

