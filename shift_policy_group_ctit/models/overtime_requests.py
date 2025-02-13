import pytz
from datetime import datetime, date, timedelta, time
from dateutil.relativedelta import relativedelta
from odoo import models, fields, tools, api, exceptions, _
from odoo.exceptions import UserError, ValidationError
from odoo.tools.misc import format_date

DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
TIME_FORMAT = "%H:%M:%S"


class OvertimeRequests(models.Model):
    _name = 'shift.overtime.request'
    _description = 'Overtime Request'
    _inherit = ['policy.mixin']
    _rec_name = 'employee_id'

    employee_id = fields.Many2one('hr.employee', string='Employee', required=True)
    department_id = fields.Many2one('hr.department', string='Department', related='employee_id.department_id')
    department_manager_id = fields.Many2one('hr.employee', string='Department Manager',
                                            related='employee_id.department_id.manager_id')
    working_days_id = fields.Many2one('shift.overtime.working.days', string='Working Days Policy',
                                      related='employee_id.contract_id.shift_policy_group_id.working_days_id')
    days_off_id = fields.Many2one('shift.overtime.days.off', string='Days Off Policy',
                                  related='employee_id.contract_id.shift_policy_group_id.days_off_id')
    start_date = fields.Date('Start Date', required=True)
    end_date = fields.Date('End Date', required=True)
    state = fields.Selection(
        string='State',
        selection=[('draft', 'Draft'),
                   ('approved', 'Approved'),
                   ],
        default='draft',
        required=False, )
    request_lines = fields.One2many(
        comodel_name='shift.request.line',
        inverse_name='request_id',
        string='Sessions',
        required=False)

    @api.constrains('start_date', 'end_date', 'employee_id')
    def check_employee(self):
        # Checking whether the user is creating leave request of his/her own
        for rec in self:
            last_requests_domain = [('employee_id', '=', rec.employee_id.id), ('state', '=', 'approved'),
                                    ('end_date', '>=', rec.start_date),
                                    ('id', '!=', rec.id)]
            last_requests = self.env[self._name].sudo().search(last_requests_domain, order='end_date desc')
            if last_requests.ids:
                raise ValidationError(
                    _(f"New Request For Employee '{rec.employee_id.name}' Should Start After {last_requests[0].end_date} To Avoid Data Duplication"))

    def action_approve(self):
        for rec in self:
            rec.state = 'approved'

    def get_overtime(self):
        self.ensure_one()
        res = {}
        emp = self.employee_id
        if not self.working_days_id and not self.days_off_id:
            raise ValidationError(_(
                'Please add Working Day policy and Days Off policy to the %s `s contract ' % emp.name))
        working_days_lines = self.working_days_id.overtime_rules
        days_off_lines = self.days_off_id.overtime_leave_rules
        if working_days_lines:
            wd_ot_af = working_days_lines.filtered(lambda l: l.status == 'after')
            wd_ot_be = working_days_lines.filtered(lambda l: l.status == 'before')

            if wd_ot_af:
                res['wd_af_rate'] = wd_ot_af[0].rate
            if wd_ot_be:
                res['wd_be_rate'] = wd_ot_be[0].rate
        else:
            res['wd_af_rate'] = res['wd_be_rate'] = 1
        if days_off_lines:
            we_ot = days_off_lines.filtered(lambda l: l.day_type == 'weekend')
            ph_ot = days_off_lines.filtered(lambda l: l.day_type == 'global')
            if we_ot:
                res['we_rate'] = we_ot[0].rate
            if ph_ot:
                res['ph_rate'] = ph_ot[0].rate
        else:
            res['we_rate'] = res['ph_rate'] = 1
        return res

    def get_attendances(self):
        for att_sheet in self:
            att_sheet.request_lines.unlink()
            att_line = self.env["shift.request.line"]
            from_date = att_sheet.start_date
            to_date = att_sheet.end_date
            emp = att_sheet.employee_id
            tz = pytz.timezone(emp.tz)
            self = self.with_context(dict(self._context, tz=emp.tz))
            if not tz:
                raise exceptions.Warning(
                    "Please add time zone for employee : %s" % emp.name)
            contracts = emp._get_contracts(from_date, to_date)
            if not contracts:
                raise ValidationError(_("Please add Contract to %s" % emp.name))

            wage = contracts[0].wage
            daily_wage = wage / 30
            hour_wage = daily_wage / 8
            calendar_id = emp.contract_id.resource_calendar_id
            if not calendar_id:
                raise ValidationError(_(
                    'Please add working hours to the %s `s contract ' % emp.name))
            all_dates = [(from_date + timedelta(days=x)) for x in
                         range((to_date - from_date).days + 1)]
            abs_cnt = 0
            late_cnt = []
            for day in all_dates:
                day_start = datetime(day.year, day.month, day.day)
                day_end = day_start.replace(hour=23, minute=59,
                                            second=59)
                day_str = str(day.weekday())
                date = day.strftime('%Y-%m-%d')
                shift_intervals, limit_before, limit_after = att_sheet._get_shift_intervals(emp=emp, day=day)
                work_intervals = att_sheet._get_work_intervals(calendar_id, day_start, day_end, tz)
                attendance_intervals = self.get_attendance_intervals(emp, day_start, day_end, tz)
                leaves = self._get_emp_leave_intervals(emp, day_start, day_end)
                public_holiday = self.get_public_holiday(date, emp)
                reserved_intervals = []
                overtime_policy = self.get_overtime()
                abs_flag = False
                if shift_intervals:
                    if public_holiday:
                        if attendance_intervals:
                            for attendance_interval in attendance_intervals:
                                overtime = attendance_interval[1] - \
                                           attendance_interval[0]
                                float_overtime = overtime.total_seconds() / 3600
                                if float_overtime:
                                    emp_hours = float_overtime
                                    manager_hours = emp_hours
                                    rate = overtime_policy['ph_rate']
                                    total = manager_hours * rate * hour_wage
                                    day_type = "Public Holiday"
                                    hour_type = "Public Holiday Hours"
                                    ac_sign_in = attendance_interval[0]
                                    ac_sign_out = attendance_interval[1]
                                    values = {
                                        'date_from': ac_sign_in,
                                        'date_to': ac_sign_out,
                                        'compensation': "Financial",
                                        'day_type': day_type,
                                        'emp_hours': emp_hours,
                                        'hour_type': hour_type,
                                        'manager_hours': manager_hours,
                                        'rate': rate,
                                        'total': total,
                                        'request_id': self.id
                                    }
                                    att_line.create(values)
                    else:
                        for shift in shift_intervals:
                            if attendance_intervals:
                                for attendance_interval in attendance_intervals:
                                    pl_working_hours = (shift[2] - shift[1]).seconds / 3600
                                    ac_working_hours = (attendance_interval[1] - attendance_interval[
                                        0]).seconds / 3600
                                    if ac_working_hours > pl_working_hours:
                                        if shift[1] > attendance_interval[0]:
                                            wd_type = 'be'
                                        else:
                                            wd_type = 'af'
                                        overtime = ac_working_hours - pl_working_hours
                                        if overtime:
                                            rate = 0
                                            day_type = ''
                                            hour_type = ''
                                            if wd_type == 'af':
                                                rate = overtime_policy['wd_af_rate']
                                                day_type = 'Working Day'
                                                hour_type = 'After Working Hours'
                                            if wd_type == 'be':
                                                rate = overtime_policy['wd_be_rate']
                                                day_type = 'Working Day'
                                                hour_type = 'Before Working Hours'
                                            emp_hours = overtime
                                            manager_hours = emp_hours
                                            total = manager_hours * rate * hour_wage
                                            values = {
                                                'date_from': attendance_interval[0],
                                                'date_to': attendance_interval[1],
                                                'compensation': "Financial",
                                                'day_type': day_type,
                                                'emp_hours': emp_hours,
                                                'hour_type': hour_type,
                                                'manager_hours': manager_hours,
                                                'rate': rate,
                                                'total': total,
                                                'request_id': self.id
                                            }
                                            att_line.create(values)
                else:
                    if attendance_intervals:
                        print('day', day)
                        for attendance_interval in attendance_intervals:
                            if day == attendance_interval[0].date():
                                overtime = attendance_interval[1] - \
                                           attendance_interval[0]
                                float_overtime = overtime.total_seconds() / 3600
                                print('attendance_interval11',attendance_interval[1])
                                print('attendance_interval000',attendance_interval[0])
                                print('float_overtime',float_overtime)
                                if float_overtime:
                                    emp_hours = float_overtime
                                    manager_hours = emp_hours
                                    rate = overtime_policy['we_rate']
                                    total = manager_hours * rate * hour_wage
                                    day_type = 'Weekend'
                                    hour_type = 'Weekend Hours'
                                    ac_sign_in = attendance_interval[0]
                                    ac_sign_out = attendance_interval[1]
                                    values = {
                                        'date_from': ac_sign_in,
                                        'date_to': ac_sign_out,
                                        'compensation': "Financial",
                                        'day_type': day_type,
                                        'emp_hours': emp_hours,
                                        'hour_type': hour_type,
                                        'manager_hours': manager_hours,
                                        'rate': rate,
                                        'total': total,
                                        'request_id': self.id
                                    }
                                    att_line.create(values)


class RequestLine(models.Model):
    _name = 'shift.request.line'
    _description = 'Overtime Leave Line'

    date_from = fields.Datetime('From', readonly=True)
    date_to = fields.Datetime('To', readonly=True)
    compensation = fields.Char('Compensation', readonly=True)
    day_type = fields.Char('Day Type', readonly=True)
    hour_type = fields.Char('Hour Type', readonly=True)
    emp_hours = fields.Float('Employee Hours(hrs)', readonly=True)
    manager_hours = fields.Float('Manager Hours(hrs)')
    rate = fields.Float('Rate', readonly=True)
    total = fields.Float('Total', readonly=True)
    is_manager_approved = fields.Boolean('Is Manager Approve', default=True, readonly=True)
    request_id = fields.Many2one('shift.overtime.request', string='Overtime Request')

    @api.onchange('manager_hours')
    def _onchange_manager_hours(self):
        emp = self.request_id.employee_id
        from_date = self.request_id.start_date
        to_date = self.request_id.end_date
        contracts = emp._get_contracts(from_date, to_date)
        wage = contracts[0].wage
        daily_wage = wage / 30
        hour_wage = daily_wage / 8
        for rec in self:
            rec.total = rec.manager_hours * rec.rate * hour_wage

    def action_refuse(self):
        for rec in self:
            rec.total = 0.0
            rec.is_manager_approved = False
