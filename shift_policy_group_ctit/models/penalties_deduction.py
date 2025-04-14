from odoo import fields, models, api,_
from odoo.exceptions import ValidationError, UserError


class PenaltiesDeduction(models.Model):
    _name = 'shift.penalties.deduction'
    _description = 'Penalties Deduction'
    _rec_name = 'penalties_id'

    employee_id = fields.Many2one('hr.employee', string='Employee')
    penalties_id = fields.Many2one('shift.penalties.policy', string='Penalties',related='employee_id.contract_id.shift_policy_group_id.penalties_policy_id',readonly=True)
    action = fields.Many2one('shift.penalties.policy.line', string='Action', domain="[('penalties_policy_id', '=',penalties_id)]")
    date = fields.Date()
    state = fields.Selection(
        string='State',
        selection=[('draft', 'Draft'),
                   ('approved', 'Approved'),
                   ('cancel', 'Canceled'),
                   ],
        default='draft',
        required=False, )
    description = fields.Text()

    def action_approve(self):
        for rec in self:
            rec.state = 'approved'

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'

    def unlink(self):
        for rec in self:
            if rec.state not in ('draft', 'cancel'):
                raise UserError(
                    'You cannot delete a record which is not in draft or cancelled state')
        return super(PenaltiesDeduction, self).unlink()
