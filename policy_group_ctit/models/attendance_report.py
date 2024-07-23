import pytz
from datetime import datetime, date, timedelta, time
from dateutil.relativedelta import relativedelta
from odoo import models, fields, tools, api, exceptions, _
from odoo.exceptions import UserError, ValidationError
from odoo.tools.misc import format_date

DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
TIME_FORMAT = "%H:%M:%S"


class AttendanceReport(models.TransientModel):
    _name = 'attendance.report'
    _description = 'Attendance Report'
    _inherit = ['policy.mixin']

    employee_id = fields.Many2one(comodel_name='hr.employee', string='Employee',
                                  required=True)
    date_from = fields.Date(string='Date From', required=True,
                            default=lambda self: fields.Date.to_string(
                                date.today().replace(day=1)), )
    date_to = fields.Date(string='Date To', required=True,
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
            self.env["attendance.report.line"].search([]).unlink()
            att_line = self.env["attendance.report.line"]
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
            policy_id = emp.contract_id.policy_group_id
            late_policy = policy_id.late_policy_id
            if not policy_id:
                raise ValidationError(_(
                    'Please add Attendance Policy Group to the %s `s contract ' % emp.name))

            all_dates = [(from_date + timedelta(days=x)) for x in
                         range((to_date - from_date).days + 1)]
            abs_cnt = 0
            late_cnt = 0
            for day in all_dates:
                day_start = datetime(day.year, day.month, day.day)
                day_end = day_start.replace(hour=23, minute=59,
                                            second=59)
                day_str = str(day.weekday())
                date = day.strftime('%Y-%m-%d')
                work_intervals = att_sheet._get_work_intervals(calendar_id, day_start, day_end, tz)
                attendance_intervals = self.get_attendance_intervals(emp,
                                                                     day_start,
                                                                     day_end,
                                                                     tz)
                leaves = self._get_emp_leave_intervals(emp, day_start, day_end)
                public_holiday = self.get_public_holiday(date, emp)
                reserved_intervals = []
                abs_flag = False
                if work_intervals:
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
                                    float_ac_sign_in = self._get_float_from_time(
                                        acc_sign_in)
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
                        for i, work_interval in enumerate(work_intervals):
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
                            diff_time = timedelta(hours=00, minutes=00,
                                                  seconds=00)
                            late_in = timedelta(hours=00, minutes=00,
                                                seconds=00)
                            overtime = timedelta(hours=00, minutes=00,
                                                 seconds=00)
                            for j, att_interval in enumerate(
                                    attendance_intervals):
                                if max(work_interval[0], att_interval[0]) < min(
                                        work_interval[1], att_interval[1]):
                                    current_att_interval = att_interval
                                    ac_sign_in = self.convert_date_to_my_tz(date=current_att_interval[0], tz=tz)
                                    ac_sign_out = self.convert_date_to_my_tz(date=current_att_interval[1], tz=tz)
                                    acc_sign_in = ac_sign_in + relativedelta(hours=-1)
                                    acc_sign_out = ac_sign_out + relativedelta(hours=-1)
                                    if i + 1 < len(work_intervals):
                                        next_work_interval = work_intervals[
                                            i + 1]
                                        if max(next_work_interval[0],
                                               current_att_interval[0]) < min(
                                            next_work_interval[1],
                                            current_att_interval[1]):
                                            split_att_interval = (
                                                next_work_interval[0],
                                                current_att_interval[1])
                                            current_att_interval = (
                                                current_att_interval[0],
                                                next_work_interval[0])
                                            attendance_intervals[
                                                j] = current_att_interval
                                            attendance_intervals.insert(j + 1,
                                                                        split_att_interval)
                                    att_work_intervals.append(
                                        current_att_interval)
                            reserved_intervals += att_work_intervals
                            pl_sign_in = self._get_float_from_time(
                                pytz.utc.localize(work_interval[0]).astimezone(
                                    tz))
                            pl_sign_out = self._get_float_from_time(
                                pytz.utc.localize(work_interval[1]).astimezone(
                                    tz))
                            pl_sign_in_time = pytz.utc.localize(
                                work_interval[0]).astimezone(tz)
                            pl_sign_out_time = pytz.utc.localize(
                                work_interval[1]).astimezone(tz)
                            status = "wd"
                            if att_work_intervals:
                                if len(att_work_intervals) > 1:
                                    # print("there is more than one interval for that work interval")
                                    late_in_interval = (
                                        work_interval[0],
                                        acc_sign_in)
                                    overtime_interval = (
                                        work_interval[0],
                                        acc_sign_in)
                                    if overtime_interval[0] < overtime_interval[
                                        1]:
                                        overtime = timedelta(hours=0, minutes=0,
                                                             seconds=0)
                                    else:
                                        overtime = overtime_interval[0] - \
                                                   overtime_interval[1]
                                    remain_interval = (
                                        att_work_intervals[0][1],
                                        work_interval[1])
                                    # print'first remain intervals is',remain_interval
                                    for att_work_interval in att_work_intervals:
                                        float_worked_hours += (
                                                                      att_work_interval[
                                                                          1] -
                                                                      att_work_interval[
                                                                          0]).total_seconds() / 3600
                                        # print'float worked hors is', float_worked_hours
                                        if att_work_interval[1] <= \
                                                remain_interval[0]:
                                            continue
                                        if att_work_interval[0] >= \
                                                remain_interval[1]:
                                            break
                                        if remain_interval[0] < \
                                                att_work_interval[0] < \
                                                remain_interval[1]:
                                            diff_intervals.append((
                                                remain_interval[
                                                    0],
                                                att_work_interval[
                                                    0]))
                                            remain_interval = (
                                                att_work_interval[1],
                                                remain_interval[1])
                                    if remain_interval and remain_interval[0] <= \
                                            work_interval[1]:
                                        diff_intervals.append((remain_interval[
                                                                   0],
                                                               work_interval[
                                                                   1]))
                                else:
                                    late_in_interval = (
                                        work_interval[0],
                                        acc_sign_in)
                                    overtime_interval = (
                                        work_interval[0],
                                        acc_sign_in)
                                    if overtime_interval[0] < overtime_interval[
                                        1]:
                                        overtime = timedelta(hours=0, minutes=0,
                                                             seconds=0)
                                        diff_intervals.append((
                                            overtime_interval[
                                                1],
                                            overtime_interval[
                                                0]))
                                    else:
                                        overtime = overtime_interval[0] - \
                                                   overtime_interval[1]
                                    float_ac_sign_in = self._get_float_from_time(acc_sign_in)
                                    float_ac_sign_out = self._get_float_from_time(acc_sign_out)
                                    worked_hours = att_work_intervals[0][1] - \
                                                   att_work_intervals[0][0]
                                    float_worked_hours = worked_hours.total_seconds() / 3600
                                    float_ac_sign_out = float_ac_sign_in + float_worked_hours
                            else:
                                late_in_interval = []
                                diff_intervals.append(
                                    (work_interval[0], work_interval[1]))

                                status = "wd"
                            if diff_intervals:
                                for diff_in in diff_intervals:
                                    if leaves:
                                        status = "wd"
                                        diff_clean_intervals = calendar_id.att_interval_without_leaves(
                                            diff_in, leaves)
                                        for diff_clean in diff_clean_intervals:
                                            diff_time += diff_clean[1] - \
                                                         diff_clean[0]
                                    else:
                                        diff_time += diff_in[1] - diff_in[0]
                            if late_in_interval:
                                if late_in_interval[1] < late_in_interval[0]:
                                    late_in = timedelta(hours=0, minutes=0,
                                                        seconds=0)
                                else:
                                    if leaves:
                                        late_clean_intervals = calendar_id.att_interval_without_leaves(
                                            late_in_interval, leaves)
                                        for late_clean in late_clean_intervals:
                                            late_in += late_clean[1] - \
                                                       late_clean[0]
                                    else:
                                        late_in = late_in_interval[1] - \
                                                  late_in_interval[0]
                            is_late = False
                            rule_name = 'none'
                            amount = 0
                            value = 0
                            salary_rules = late_policy.employee_late
                            for rule in salary_rules:
                                if rule.code == 'BASIC':
                                    amount += contract_id.wage
                                if rule.code == 'HOUS':
                                    amount += sum(
                                        contract_id.allowances_ids.filtered(lambda l: l.allowance_id.type == 'housing').mapped(
                                            'total'))
                                if rule.code == 'TRAN':
                                    amount += sum(
                                        contract_id.allowances_ids.filtered(
                                            lambda l: l.allowance_id.type == 'transportation').mapped('total'))
                                if rule.code == 'OTHRALLO':
                                    amount += sum(
                                        contract_id.allowances_ids.filtered(lambda l: l.allowance_id.type == 'other').mapped(
                                            'total'))
                            daily_wage = amount / 30
                            float_overtime = overtime.total_seconds() / 3600
                            float_late = late_in.total_seconds() / 3600
                            act_float_late = late_in.total_seconds() / 3600
                            pl_working_hours = (work_interval[1] - work_interval[0]).seconds / 3600
                            float_pl_sign_in = self._get_float_from_time(work_interval[0])
                            float_pl_sign_out = self._get_float_from_time(work_interval[1])
                            max_sign_in = float_pl_sign_in + late_policy.allow_sign_in / 60
                            if act_float_late * 60 >= late_policy.allow_sign_in:
                                late_cnt += 1
                                is_late = True
                                late_lines = late_policy.late_policy_ids
                                for line in late_lines:
                                    if line.to_time >= act_float_late * 60 >= line.from_time:
                                        rule_name = line.name
                                        if late_cnt >= line.apply:
                                            if line.action == 'fixed':
                                                value = line.amount
                                            elif line.action == 'percentage':
                                                value = (line.amount / 100) * daily_wage
                                            elif line.action == 'days':
                                                value = line.amount * daily_wage
                                            print('day:', day, 'no:', late_cnt, 'act_float_late:', act_float_late,'value:', value)

                            float_diff = diff_time.total_seconds() / 3600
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
                                'late_in': act_float_late,
                                'value': value,
                                'rule_name': rule_name,
                                'pl_sign_out': float_pl_sign_out,
                                'pl_worked_hours': pl_working_hours,
                                'worked_hours': float_worked_hours,
                            }
                            att_line.create(values)
                        out_work_intervals = [x for x in attendance_intervals if
                                              x not in reserved_intervals]
                        if out_work_intervals:
                            for att_out in out_work_intervals:
                                overtime = att_out[1] - att_out[0]
                                ac_sign_in = self._get_float_from_time(
                                    pytz.utc.localize(att_out[0]).astimezone(
                                        tz))
                                ac_sign_out = self._get_float_from_time(
                                    pytz.utc.localize(att_out[1]).astimezone(
                                        tz))
                                float_worked_hours = overtime.total_seconds() / 3600
                                ac_sign_out = ac_sign_in + float_worked_hours
                                float_overtime = overtime.total_seconds() / 3600
                                values = {
                                    'employee_id': emp.id,
                                    'date': date,
                                    'day': day_str,
                                    'ac_sign_in': ac_sign_in,
                                    'ac_sign_out': ac_sign_out,
                                    'early_overtime': float_overtime,
                                    'worked_hours': float_worked_hours,
                                }
                                att_line.create(values)
                else:
                    if attendance_intervals:
                        # print "thats weekend be over time "
                        for attendance_interval in attendance_intervals:
                            overtime = attendance_interval[1] - \
                                       attendance_interval[0]
                            ac_sign_in = pytz.utc.localize(
                                attendance_interval[0]).astimezone(tz)
                            ac_sign_out = pytz.utc.localize(
                                attendance_interval[1]).astimezone(tz)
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
    _name = 'attendance.report.line'

    att_report_line = fields.Char()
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
        action = self.env.ref('policy_group_ctit.action_get_att_data').read()[0]
        return action

