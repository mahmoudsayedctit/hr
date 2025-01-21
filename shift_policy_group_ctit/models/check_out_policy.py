from odoo import models, fields,api,_


class CheckOutEarly(models.Model):
    _name = 'shift.check.out.early'
    _description = 'Check Out Early Policy'

    name = fields.Char(string='Policy Name', required=True)
    check_out_rule= fields.Many2many('hr.salary.rule', domain="[('category_id.code','!=','DED')]",
                                     string='Employee Check Out', required=True)
    allow_sign_out = fields.Float(string='Allow Sign Out')
    deduction_on_check_minutes = fields.Boolean(string='Apply Deduction On Early Minutes')
    repeat_count = fields.Boolean(string='Repeat Count')
    check_out_policy_ids = fields.One2many('shift.check.out.lines', 'policy_id',copy=True, string='Check Out Policy',
                                           required=True)





class CheckOutLines(models.Model):
    _name = 'shift.check.out.lines'
    _description = 'Check Out Details'

    name = fields.Char(string='Name', compute='_get_name')
    from_time = fields.Integer(string='From')
    to_time = fields.Integer(string='To')
    apply = fields.Integer(string='Apply')
    action = fields.Selection([
        ('fixed', 'Fixed'),
        ('percentage', 'Percentage'),
        ('days', 'Days'),
        ('warning', 'Warning')
    ], string='Action')
    amount = fields.Float(string='Amount')
    policy_id = fields.Many2one('shift.check.out.early', string='Policy')

    @api.depends('from_time','to_time')
    def _get_name(self):
        for rec in self:
            rec.name = None
            if rec.from_time and rec.to_time:
                rec.name = f"{rec.from_time} To {rec.to_time}"