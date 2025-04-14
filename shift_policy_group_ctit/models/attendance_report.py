import pytz
from datetime import datetime, date, timedelta, time
from dateutil.relativedelta import relativedelta
from odoo import models, fields, tools, api, exceptions, _
from odoo.exceptions import UserError, ValidationError
from odoo.tools.misc import format_date

DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
TIME_FORMAT = "%H:%M:%S"


class AttendanceReport(models.TransientModel):
    _name = 'shift.attendance.report'
    _description = 'Attendance Report'
    _inherit = ['policy.mixin']

    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee',
                                  required=True)
    date_from = fields.Date(string='Date From', readonly=False, required=True,
                            default=lambda self: fields.Date.to_string(
                                date.today().replace(day=1)), )
    date_to = fields.Date(string='Date To', readonly=False, required=True,
                          default=lambda self: fields.Date.to_string(
                              (datetime.now() + relativedelta(months=+1, day=1,
                                                              days=-1)).date()))

    def reload(self):
        return {
            'type': 'ir.actions.client',
            'tag': 'reload',
        }

    def get_attendance_report(self):
        for att_sheet in self:
            self.env["shift.attendance.report.line"].search([]).unlink()
            att_line = self.env["shift.attendance.report.line"]
            # att_line.unlink()
            from_date = att_sheet.date_from
            to_date = att_sheet.date_to
            emp = att_sheet.employee_id
            contract_id = emp.contract_id
            tz = pytz.timezone(emp.tz)
            if not tz:
                raise exceptions.Warning(
                    "Please add time zone for employee : %s" % emp.name)
            calendar_id = emp.contract_id.resource_calendar_id
            if not calendar_id:
                raise ValidationError(_(
                    'Please add working hours to the %s `s contract ' % emp.name))
            policy_id = emp.contract_id.shift_policy_group_id
            late_policy = policy_id.late_policy_id
            check_out_policy = policy_id.check_out_policy_id
            if not policy_id:
                raise ValidationError(_(
                    'Please add Shift Attendance Policy Group to the %s `s contract ' % emp.name))

            all_dates = [(from_date + timedelta(days=x)) for x in
                         range((to_date - from_date).days + 1)]
            abs_cnt = 0
            late_cnt = 0
            late_counts = {}
            check_out_counts = {}
            check_out_cnt = 0
            for day in all_dates:
                day_start = datetime(day.year, day.month, day.day)
                day_end = day_start.replace(hour=23, minute=59,
                                            second=59)
                day_str = str(day.weekday())
                date = day.strftime('%Y-%m-%d')
                shift_intervals, limit_before, limit_after = att_sheet._get_shift_intervals(emp=emp, day=day)
                attendance_intervals = self.get_attendance_intervals(emp, day_start, day_end, tz)
                leaves = self._get_emp_leave_intervals(emp, day_start, day_end)
                public_holiday = self.get_public_holiday(date, emp)
                reserved_intervals = []
                abs_flag = False
                if shift_intervals:
                    if public_holiday:
                        if attendance_intervals:
                            for attendance_interval in attendance_intervals:
                                overtime = attendance_interval[1] - \
                                           attendance_interval[0]
                                float_overtime = overtime.total_seconds() / 3600
                                if float_overtime:
                                    ac_sign_in = pytz.utc.localize(
                                        attendance_interval[0]).astimezone(tz)
                                    acc_sign_in = ac_sign_in + relativedelta(hours=-1)
                                    float_ac_sign_in = self._get_float_from_time(acc_sign_in)
                                    ac_sign_out = pytz.utc.localize(
                                        attendance_interval[1]).astimezone(tz)
                                    worked_hours = attendance_interval[1] - \
                                                   attendance_interval[0]
                                    float_worked_hours = worked_hours.total_seconds() / 3600
                                    float_ac_sign_out = float_ac_sign_in + float_worked_hours
                                    values = {
                                        'employee_id': emp.id,
                                        'date': date,
                                        'day': day_str,
                                        'status': 'ph',
                                        'ac_sign_in': float_ac_sign_in,
                                        'ac_sign_out': float_ac_sign_out,
                                        'worked_hours': float_worked_hours,
                                        'early_overtime': float_overtime,
                                    }
                                    att_line.create(values)
                        else:
                            values = {
                                'employee_id': emp.id,
                                'date': date,
                                'day': day_str,
                                'status': 'ph',
                            }
                            att_line.create(values)
                    else:
                        for shift in shift_intervals:
                            print('shift[1]', shift[1])
                            print('shift[2]', shift[2])
                            float_worked_hours = 0
                            att_work_intervals = []
                            diff_intervals = []
                            late_in_interval = []
                            float_ac_sign_in = 0
                            ac_sign_in = 0
                            acc_sign_in = 0
                            float_ac_sign_out = 0
                            ac_sign_out = 0
                            acc_sign_out = 0
                            is_late = False
                            late_in = timedelta(hours=00, minutes=00,
                                                seconds=00)
                            rule_name = 'none'
                            overtime = 0
                            amount = 0
                            early_amount = 0
                            value = 0
                            salary_rules = late_policy.employee_late
                            for rule in salary_rules:
                                if rule.code == 'BASIC':
                                    amount += contract_id.wage
                                if rule.code == 'HOUS':
                                    amount += sum(
                                        contract_id.allowances_ids.filtered(
                                            lambda l: l.allowance_id.type == 'housing').mapped(
                                            'total'))
                                if rule.code == 'TRAN':
                                    amount += sum(
                                        contract_id.allowances_ids.filtered(
                                            lambda l: l.allowance_id.type == 'transportation').mapped('total'))
                                if rule.code == 'OTHRALLO':
                                    amount += sum(
                                        contract_id.allowances_ids.filtered(
                                            lambda l: l.allowance_id.type == 'other').mapped(
                                            'total'))
                            daily_wage = amount / 30
                            for attendance_interval in attendance_intervals:
                                pl_working_hours = (shift[2] - shift[1]).seconds / 3600
                                ac_working_hours = (attendance_interval[1] - attendance_interval[0]).seconds / 3600

                                current_att_interval = attendance_interval
                                ac_sign_in = self.convert_date_to_my_tz(date=current_att_interval[0], tz=tz) + timedelta(hours=-1)
                                pl_sign_in = self.convert_date_to_my_tz(date=shift[1], tz=tz) + timedelta(hours=-1)
                                ac_sign_out = self.convert_date_to_my_tz(date=current_att_interval[1], tz=tz) + timedelta(hours=-1)
                                pl_sign_out = self.convert_date_to_my_tz(date=shift[2], tz=tz) + timedelta(hours=-1)
                                if ac_working_hours > pl_working_hours:
                                    overtime = ac_working_hours - pl_working_hours
                                if shift[1] < attendance_interval[0]:
                                    late_in = attendance_interval[0] - shift[1]
                                    float_late = late_in.total_seconds() / 60
                                    if float_late > limit_after:
                                        late_cnt += 1
                                        is_late = True
                                        late_lines = late_policy.late_policy_ids
                                        for line in late_lines:
                                            if line.to_time >= float_late >= line.from_time:
                                                rule_name = line.name
                                                last_late_lines = late_policy.late_policy_ids.filtered(
                                                    lambda l: l.name == line.name)
                                                if line.id in late_counts:
                                                    late_counts[line.id] += 1
                                                else:
                                                    late_counts[line.id] = 1

                                                if late_policy.repeat_count and late_counts[line.id] > \
                                                        last_late_lines[-1].apply:
                                                    late_counts[line.id] = 1
                                                    print('lllllllllllllll', last_late_lines[-1].apply)

                                                if late_counts[line.id] >= line.apply:
                                                    if line.action == 'fixed':
                                                        value = line.amount
                                                    elif line.action == 'percentage':
                                                        value = (line.amount / 100) * daily_wage
                                                    elif line.action == 'days':
                                                        value = line.amount * daily_wage
                                                    print('day:', day, 'no:', late_counts[line.id],
                                                          'act_float_late:', float_late, 'daily_wage:', daily_wage,
                                                          'value:', value)
                                elif shift[2] > attendance_interval[1]:
                                    late_in = shift[2] - attendance_interval[1]
                                    float_check_out = late_in.total_seconds() / 60
                                    salary_checkout_rules = check_out_policy.check_out_rule
                                    for rule in salary_checkout_rules:
                                        if rule.code == 'BASIC':
                                            early_amount += contract_id.wage
                                        if rule.code == 'HOUSALL':
                                            early_amount += contract_id.housing_allowance
                                        if rule.code == 'OTHERALW':
                                            early_amount += contract_id.other_allowance
                                    early_daily_wage = early_amount / 30
                                    if float_check_out > limit_before:
                                        check_out_cnt += 1
                                        check_out_lines = check_out_policy.check_out_policy_ids
                                        for line in check_out_lines:
                                            if line.to_time >= float_check_out >= line.from_time:
                                                rule_name = line.name
                                                check_out_last_lines = check_out_policy.check_out_policy_ids.filtered(
                                                    lambda l: l.name == line.name)
                                                if line.id in check_out_counts:
                                                    check_out_counts[line.id] += 1
                                                else:
                                                    check_out_counts[line.id] = 1

                                                if check_out_policy.repeat_count and check_out_counts[line.id] > \
                                                        check_out_last_lines[-1].apply:
                                                    check_out_counts[line.id] = 1
                                                    print('oooooooooooo', check_out_last_lines[-1].apply)

                                                if check_out_counts[line.id] >= line.apply:
                                                    if line.action == 'fixed':
                                                        value = line.amount
                                                    elif line.action == 'percentage':
                                                        value = (line.amount / 100) * early_daily_wage
                                                    elif line.action == 'days':
                                                        value = line.amount * early_daily_wage
                                                    print('day:', day, 'no:', check_out_counts[line.id],
                                                          'float_check_out:', float_check_out, 'value:', value)
                                float_late = late_in.total_seconds() / 3600
                                float_overtime = overtime
                                float_worked_hours = (attendance_interval[1] - attendance_interval[0]).seconds / 3600
                                pl_working_hours = (shift[2] - shift[1]).seconds / 3600
                                float_pl_sign_in = self._get_float_from_time(pl_sign_in)
                                float_pl_sign_out = self._get_float_from_time(pl_sign_out)
                                max_sign_in = float_pl_sign_in + (limit_after / 60 or late_policy.allow_sign_in / 60)
                                float_ac_sign_in = self._get_float_from_time(ac_sign_in)
                                float_ac_sign_out = float_ac_sign_in + float_worked_hours

                                values = {
                                    'employee_id': emp.id,
                                    'date': date,
                                    'day': day_str,
                                    'status': 'wd',
                                    'pl_sign_in': float_pl_sign_in,
                                    'max_sign_in': max_sign_in,
                                    'ac_sign_in': float_ac_sign_in,
                                    'ac_sign_out': float_ac_sign_out,
                                    'is_late': is_late,
                                    'early_overtime': float_overtime,
                                    'late_in': float_late,
                                    'value': value,
                                    'rule_name': rule_name,
                                    'pl_sign_out': float_pl_sign_out,
                                    'pl_worked_hours': pl_working_hours,
                                    'worked_hours': float_worked_hours,
                                }
                                att_line.create(values)
                else:
                    if attendance_intervals:
                        for attendance_interval in attendance_intervals:
                            if day == attendance_interval[0].date():
                                overtime = attendance_interval[1] - \
                                           attendance_interval[0]
                                float_overtime = overtime.total_seconds() / 3600
                                ac_sign_in = pytz.utc.localize(
                                    attendance_interval[0]).astimezone(tz)
                                ac_sign_out = pytz.utc.localize(
                                    attendance_interval[1]).astimezone(tz)
                                worked_hours = attendance_interval[1] - \
                                               attendance_interval[0]
                                float_worked_hours = worked_hours.total_seconds() / 3600
                                acc_sign_in = ac_sign_in + relativedelta(hours=-1)
                                acc_sign_out = ac_sign_out + relativedelta(hours=-1)
                                values = {
                                    'employee_id': emp.id,
                                    'date': date,
                                    'day': day_str,
                                    'ac_sign_in': self._get_float_from_time(
                                        acc_sign_in),
                                    'ac_sign_out': self._get_float_from_time(
                                        acc_sign_out),
                                    'status': 'weekend',
                                    'early_overtime': float_overtime,
                                    'worked_hours': float_worked_hours,
                                }
                                att_line.create(values)
                    else:
                        values = {
                            'employee_id': emp.id,
                            'date': date,
                            'day': day_str,
                            'status': 'weekend',
                        }
                        att_line.create(values)

        return self.reload()


class AttendanceReportLine(models.Model):
    _name = 'shift.attendance.report.line'

    shift_att_report_line = fields.Char()
    date = fields.Date("Date")
    day = fields.Selection([
        ('0', 'Monday'),
        ('1', 'Tuesday'),
        ('2', 'Wednesday'),
        ('3', 'Thursday'),
        ('4', 'Friday'),
        ('5', 'Saturday'),
        ('6', 'Sunday')
    ], 'Day of Week', readonly=True, index=True, )
    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee')
    pl_sign_in = fields.Float("Planned Check in", readonly=True)
    max_sign_in = fields.Float("Max Check in", readonly=True)
    pl_sign_out = fields.Float("Planned Check out", readonly=True)
    worked_hours = fields.Float("Actual Worked Hours", readonly=True)
    pl_worked_hours = fields.Float("Planed Worked Hours", readonly=True)
    ac_sign_in = fields.Float("Actual Check in", readonly=True)
    ac_sign_out = fields.Float("Actual Check out", readonly=True)
    early_overtime = fields.Float("Early Overtime", readonly=True)
    late_in = fields.Float("Delay In/min", readonly=True)
    is_late = fields.Boolean('Is Late', readonly=True)
    rule_name = fields.Char('Rule Name')
    diff_time = fields.Float("Diff Time",
                             help="Diffrence between the working time and attendance time(s) ",
                             readonly=True)
    act_late_in = fields.Float("Actual Late In", readonly=True)
    act_diff_time = fields.Float("Actual Diff Time",
                                 help="Diffrence between the working time and attendance time(s) ",
                                 readonly=True)
    status = fields.Selection(string="Day Status",
                              selection=[('weekend', 'Week End'),
                                         ('ph', 'Public Holiday'),
                                         ('wd', 'Working Day'), ],
                              required=False, readonly=True)
    value = fields.Float('Value', readonly=True)

    @api.model
    def action_get_attendance(self):
        action = self.env.ref('shift_policy_group_ctit.action_get_att_data').read()[0]
        return action
