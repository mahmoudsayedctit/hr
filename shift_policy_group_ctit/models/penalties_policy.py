from odoo import fields, models, api,_


class PenaltiesPolicy(models.Model):
    _name = 'shift.penalties.policy'
    _description = 'Penalties Policy'

    name = fields.Char(string='Policy Name', required=True)
    deduction_policy_rules = fields.Many2many(
        comodel_name='hr.salary.rule',
        domain = "[('category_id.code','!=','DED')]",
        string='Deduction Policy Rulers', required=True)
    penalties_policy_line = fields.One2many(
        comodel_name='shift.penalties.policy.line',
        inverse_name='penalties_policy_id',
        string='Penalties Policy',
        required=True)


class PenaltiesPolicyLine(models.Model):
    _name = 'shift.penalties.policy.line'
    _description = 'Penalties Policy Line'

    name = fields.Many2one('shift.policy.name')
    repeat = fields.Integer('Repeat')
    action = fields.Selection(
        string='Action',
        selection=[('fixed', 'Fixed'),
                   ('percentage', 'Percentage'),
                   ('days', 'Days'),
                   ('warning', 'Warning'),
                   ],
        required=False, )
    amount = fields.Float('Amount')
    penalties_policy_id = fields.Many2one('shift.penalties.policy',string='Penalties Policy')


class PolicyName(models.Model):
    _name = 'shift.policy.name'
    _description = 'Policy name'

    name = fields.Char()
