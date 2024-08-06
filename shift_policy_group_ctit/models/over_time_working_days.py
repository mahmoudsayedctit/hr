from odoo import fields, models, api,_


class OvertimeWorkingDays(models.Model):
    _name = 'shift.overtime.working.days'
    _description = 'Overtime Working Days'

    name = fields.Char('Name',required=True,)
    emp_rules = fields.Many2many(
        comodel_name='hr.salary.rule',
        string='Employee Rule',
        required=True,
        domain="[('category_id.code','!=','DED')]")
    overtime_rules = fields.One2many(
        comodel_name='shift.overtime.rules.line',
        inverse_name='overtime_id',
        string='Overtime Rules',
        required=True)


class OvertimeRulesLine(models.Model):
    _name = 'shift.overtime.rules.line'
    _description = 'Overtime Rules Line'

    compensation = fields.Char('Compensation', default='Financial', readonly=True)
    rate_per = fields.Char('Rate Per', default='Hours', readonly=True)
    status = fields.Selection(
        string='Status',
        selection=[('before', 'Before'),
                   ('after', 'After'),
                   ],
        required=False, )
    rate = fields.Float('Rate')
    overtime_id = fields.Many2one('shift.overtime.working.days',string='Overtime Working Days')
        