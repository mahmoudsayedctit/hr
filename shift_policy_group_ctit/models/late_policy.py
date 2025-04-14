from odoo import models, fields,api,_


class LateAttendancePolicy(models.Model):
    _name = 'shift.late.attendance.policy'
    _description = 'Late Policy'

    name = fields.Char(string='Policy Name', required=True)
    employee_late = fields.Many2many('hr.salary.rule', domain="[('category_id.code','!=','DED')]",
                                     string='Employee Late', required=True)
    allow_sign_in = fields.Float(string='Allow Sign In(minutes)')
    repeat_count = fields.Boolean(string='Repeat Count')
    deduction_on_late_minutes = fields.Boolean(string='Apply Deduction On Late Minutes')
    late_policy_ids = fields.One2many('shift.late.policy', 'policy_id', string='Late Policy', required=True)


class LatePolicy(models.Model):
    _name = 'shift.late.policy'
    _description = 'Late Policy Details'

    name = fields.Char(string='Name', compute='_get_name')
    from_time = fields.Integer(string='From(minutes)')
    to_time = fields.Integer(string='To(minutes)')
    apply = fields.Integer(string='Apply')
    action = fields.Selection([
        ('fixed', 'Fixed'),
        ('percentage', 'Percentage'),
        ('days', 'Days'),
        ('warning', 'Warning')
    ], string='Action')
    amount = fields.Float(string='Amount')
    ded_late_hours = fields.Boolean(string='Deduction Late Hours')
    policy_id = fields.Many2one('shift.late.attendance.policy', string='Policy')


    @api.depends('from_time','to_time')
    def _get_name(self):
        for rec in self:
            rec.name = None
            if rec.from_time and rec.to_time:
                rec.name = f"{rec.from_time} To {rec.to_time}"
