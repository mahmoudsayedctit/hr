from odoo import fields, models, api,_


class OvertimeDaysOff(models.Model):
    _name = 'shift.overtime.days.off'
    _description = 'Overtime Days Off'

    name = fields.Char('Name',required=True,)
    emp_rules = fields.Many2many(
        comodel_name='hr.salary.rule',
        string='Employee Rule',
        required=True,
        domain="[('category_id.code','!=','DED')]")
    overtime_leave_rules = fields.One2many(
        comodel_name='shift.overtime.leave.line',
        inverse_name='leave_id',
        string='Overtime Rules',
        required=True)


class OvertimeLeaveLine(models.Model):
    _name = 'shift.overtime.leave.line'
    _description = 'Overtime Leave Line'

    compensation = fields.Char('Compensation', default='Financial', readonly=True)
    rate_per = fields.Char('Rate Per', default='Hours', readonly=True)
    day_type = fields.Selection(
        string='Day Type',
        selection=[('weekend', 'Weekend'),
                   ('global', 'Global Leave'),
                   ],
        required=False, )
    rate = fields.Float('Rate')
    leave_id = fields.Many2one('shift.overtime.days.off',string='Overtime Days Off')
        