import pytz
from datetime import datetime, date, timedelta, time
from dateutil.relativedelta import relativedelta
from odoo import models, fields, tools, api, exceptions, _
from odoo.exceptions import UserError, ValidationError
from odoo.tools.misc import format_date


class PolicyGroup(models.Model):
    _name = 'shift.policy.group'
    _description = 'Policy Group'

    name = fields.Char('Policy Group Name')
    working_days_id = fields.Many2one('shift.overtime.working.days', string='Working Days Policy', )
    days_off_id = fields.Many2one('shift.overtime.days.off', string='Days Off Policy', )
    late_policy_id = fields.Many2one('shift.late.attendance.policy', string='Late Policy', )
    absent_policy_id = fields.Many2one('shift.absent.policy', string='Absent Policy', )
    penalties_policy_id = fields.Many2one('shift.penalties.policy', string='Penalties Policy', )


class HrContract(models.Model):
    _name = 'hr.contract'
    _inherit = ['hr.contract', 'policy.mixin']

    shift_policy_group_id = fields.Many2one('shift.policy.group', string='Shift Policy Group', )

    def get_late(self, period, cnt):
        res = 0
        flag = False
        no = cnt
        emp = self.employee_id
        wage = self.wage
        daily_wage = wage / 30
        if period <= 0:
            return 0, cnt
        if not self.shift_policy_group_id.late_policy_id:
            raise ValidationError(_(
                'Please add Late policy to the %s `s contract ' % emp.name))
        if self.shift_policy_group_id.late_policy_id:
            time_ids = self.shift_policy_group_id.late_policy_id.late_policy_ids.sorted(
                key=lambda r: r.from_time, reverse=True)
            for line in time_ids:
                if line.to_time >= period >= line.from_time:
                    flag = True
                    print('noooooo',no)
                    if no >= line.apply:
                        if line.action == 'fixed':
                            res = line.amount
                        elif line.action == 'percentage':
                            res = (line.amount / 100) * daily_wage
                        elif line.action == 'days':
                            res = line.amount * daily_wage
            if not flag:
                res = 0
        print('resssssss',res)
        print('cntttt',cnt)
        return res, cnt

    def get_absence(self, cnt):
        res = 0
        flag = False
        no = cnt
        emp = self.employee_id
        wage = self.wage
        daily_wage = wage / 30
        if no <= 0:
            return 0, cnt
        if not self.shift_policy_group_id.late_policy_id:
            raise ValidationError(_(
                'Please add Absence policy to the %s `s contract ' % emp.name))
        if self.shift_policy_group_id.absent_policy_id:
            time_ids = self.shift_policy_group_id.absent_policy_id.absent_rulers_line.sorted(
                key=lambda r: r.apply_when, reverse=True)
            for line in time_ids:
                if no >= line.apply_when:
                    flag = True
                    if line.action == 'fixed':
                        res = line.amount
                    elif line.action == 'percentage':
                        res = (line.amount / 100) * daily_wage
                    elif line.action == 'days':
                        res = line.amount * daily_wage
            if not flag:
                res = 0
        return res, cnt

    def get_penalties(self, employee, day_start, day_end):
        penalties_id = self.shift_policy_group_id.penalties_policy_id
        if not penalties_id:
            raise ValidationError(_(
                'Please add Penalties policy to the %s `s contract ' % employee.name))
        penalties = self.env['penalties.deduction'].sudo().search(
            [('employee_id', '=', employee.id),
             ('penalties_id', '=', penalties_id.id),
             ('state', '=', 'approved'),
             ('date', '>=', day_start),
             ('date', '<=', day_end)],
            order="date")
        total_amount = 0.0
        tot_count = len(penalties)
        contracts = employee._get_contracts(day_start, day_end)
        if contracts:
            wage = contracts[0].wage
            daily_wage = wage / 30
            for line in penalties:
                action_type = line.action.action
                amount = line.action.amount
                if action_type == 'fixed':
                    total_amount += amount
                elif action_type == 'percentage':
                    total_amount += daily_wage * (amount / 100)
                elif action_type == 'days':
                    total_amount += daily_wage * amount
            return total_amount, tot_count

    def get_attendances(self, emp, from_date, to_date):
        for att_sheet in self:
            tz = pytz.timezone(emp.tz)
            if not tz:
                raise exceptions.Warning(
                    "Please add time zone for employee : %s" % emp.name)
            calendar_id = emp.contract_id.resource_calendar_id
            if not calendar_id:
                raise ValidationError(_(
                    'Please add working hours to the %s `s contract ' % emp.name))
            all_dates = [(from_date + timedelta(days=x)) for x in
                         range((to_date - from_date).days + 1)]

            abs_cnt = 0
            late_amount = 0
            late_dayes = 0
            late_cnt = 0
            for day in all_dates:
                day_start = datetime(day.year, day.month, day.day)
                day_end = day_start.replace(hour=23, minute=59, second=59)
                day_str = str(day.weekday())
                date = day.strftime('%Y-%m-%d')
                work_intervals = att_sheet._get_work_intervals(calendar_id, day_start, day_end, tz)
                attendance_intervals = self.get_attendance_intervals(emp, day_start, day_end, tz)
                shift_intervals, limit_before, limit_after = att_sheet._get_shift_intervals(emp=emp, day=day)
                leaves = self._get_emp_leave_intervals(emp, day_start, day_end)
                public_holiday = self.get_public_holiday(date, emp)
                if shift_intervals:
                    if not public_holiday and not leaves:
                        for shift in shift_intervals:
                            if attendance_intervals:
                                for attendance_interval in attendance_intervals:
                                    pl_working_hours = (shift[2] - shift[1]).seconds / 3600
                                    ac_working_hours = (attendance_interval[1] - attendance_interval[0]).seconds / 3600

                                    current_att_interval = attendance_interval
                                    ac_sign_in = self.convert_date_to_my_tz(date=current_att_interval[0], tz=tz)
                                    ac_sign_out = self.convert_date_to_my_tz(date=current_att_interval[1], tz=tz)
                                    print('shift[0]', shift[0])
                                    print('shift[1]', shift[1])
                                    print('shift[2]', shift[2])
                                    print('ac_sign_in', attendance_interval[0])
                                    print('ac_sign_out', attendance_interval[1])
                                    if shift[1] < attendance_interval[0]:
                                        late_in = attendance_interval[0] - shift[1]
                                        float_late = late_in.total_seconds() / 60
                                        print('late_after', late_in)
                                        print('float_late_after', float_late)
                                        print('limit_after', limit_after)
                                        if float_late > limit_after:
                                            late_cnt += 1
                                            policy_late_amount, late_cnt = att_sheet.get_late(float_late, late_cnt)
                                            late_amount += policy_late_amount
                                            late_dayes += 1
                                    elif shift[2] > attendance_interval[1]:
                                        late_in = shift[2] - attendance_interval[1]
                                        float_late = late_in.total_seconds() / 60
                                        print('late_in_before', late_in)
                                        print('float_late_before', float_late)
                                        if float_late > limit_before:
                                            late_cnt += 1
                                            policy_late_amount, late_cnt = att_sheet.get_late(float_late, late_cnt)
                                            late_amount += policy_late_amount
                                            late_dayes += 1
            return late_amount, late_dayes

    def get_absence_attendances(self, emp, from_date, to_date):
        for att_sheet in self:
            tz = pytz.timezone(emp.tz)
            if not tz:
                raise exceptions.Warning(
                    "Please add time zone for employee : %s" % emp.name)
            calendar_id = emp.contract_id.resource_calendar_id
            if not calendar_id:
                raise ValidationError(_(
                    'Please add working hours to the %s `s contract ' % emp.name))
            all_dates = [(from_date + timedelta(days=x)) for x in
                         range((to_date - from_date).days + 1)]

            abs_cnt = 0
            abs_amount = 0
            abs_dayes = 0
            for day in all_dates:
                day_start = datetime(day.year, day.month, day.day)
                day_end = day_start.replace(hour=23, minute=59,
                                            second=59)
                day_str = str(day.weekday())
                date = day.strftime('%Y-%m-%d')
                work_intervals = att_sheet._get_work_intervals(calendar_id, day_start, day_end, tz)
                shift_intervals, limit_before, limit_after = att_sheet._get_shift_intervals(emp=emp, day=day)
                attendance_intervals = self.get_attendance_intervals(emp,day_start,day_end,tz)
                leaves = self._get_emp_leave_intervals(emp, day_start, day_end)
                public_holiday = self.get_public_holiday(date, emp)
                if shift_intervals:
                    if not public_holiday and not leaves:
                        if not attendance_intervals:
                            abs_cnt += 1
                            policy_abs_amount, abs_cnt = att_sheet.get_absence(abs_cnt)
                            abs_amount += policy_abs_amount
                            abs_dayes += 1
            return abs_amount, abs_dayes
