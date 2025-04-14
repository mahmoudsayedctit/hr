from odoo import fields, models, api,_


class AbsentPolicy(models.Model):
    _name = 'shift.absent.policy'
    _description = 'Absent Policy'

    name = fields.Char('Policy Name', required=True)
    emp_absent_rules = fields.Many2many(
        comodel_name='hr.salary.rule',
        string='Employee Absent Rulers',
        domain="[('category_id.code','!=','DED')]",
        required=True)
    absent_rulers_line = fields.One2many(
        comodel_name='shift.absent.rulers.line',
        inverse_name='absent_policy_id',
        string='Absent Rulers',
        required=True)
    deduction_on_abs_day = fields.Boolean(string='Apply Deduction On Absent Day')


class AbsentRulersLine(models.Model):
    _name = 'shift.absent.rulers.line'
    _description = 'Absent Rulers Line'

    apply_when = fields.Integer('Apply when')
    action = fields.Selection(
        string='Action',
        selection=[('fixed', 'Fixed'),
                   ('percentage', 'Percentage'),
                   ('days', 'Days'),
                   ('warning', 'Warning'),
                   ],
        required=False, )
    amount = fields.Float('Amount')
    absent_policy_id = fields.Many2one('shift.absent.policy',string='Absent Policy')
        