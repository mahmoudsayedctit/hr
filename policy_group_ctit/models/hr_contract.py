import pytz
from datetime import datetime, date, timedelta, time
from dateutil.relativedelta import relativedelta
from odoo import models, fields, tools, api, exceptions, _
from odoo.exceptions import UserError, ValidationError
from odoo.tools.misc import format_date


class PolicyGroup(models.Model):
    _name = 'policy.group'
    _description = 'Policy Group'

    name = fields.Char('Policy Group Name')
    working_days_id = fields.Many2one('overtime.working.days', string='Working Days Policy', )
    days_off_id = fields.Many2one('overtime.days.off', string='Days Off Policy', )
    late_policy_id = fields.Many2one('late.attendance.policy', string='Late Policy', )
    absent_policy_id = fields.Many2one('absent.policy', string='Absent Policy', )
    penalties_policy_id = fields.Many2one('penalties.policy', string='Penalties Policy', )
    check_out_policy_id = fields.Many2one('check.out.early', string='Check Out Policy', )


class HrContract(models.Model):
    _name = 'hr.contract'
    _inherit = ['hr.contract', 'policy.mixin']

    policy_group_id = fields.Many2one('policy.group', string='Policy Group', )

    def get_late(self, period, cnt):
        res = 0
        flag = False
        # no = cnt
        late_counts = cnt
        emp = self.employee_id
        # wage = self.wage
        # daily_wage = wage / 30
        amount = 0
        if period <= 0:
            return 0, cnt
        # if not self.policy_group_id.late_policy_id:
        #     raise ValidationError(_(
        #         'Please add Late policy to the %s `s contract ' % emp.name))
        late_policy = self.policy_group_id.late_policy_id
        if late_policy:
            salary_rules = late_policy.employee_late
            for rule in salary_rules:
                if rule.code == 'BASIC':
                    amount += self.wage
                if rule.code == 'HOUS':
                    amount += sum(
                        self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'housing').mapped('total'))
                if rule.code == 'TRAN':
                    amount += sum(
                        self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'transportation').mapped('total'))
                if rule.code == 'OTHRALLO':
                    amount += sum(
                        self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'other').mapped('total'))
            daily_wage = amount / 30
            hour_wage = daily_wage / (self.resource_calendar_id.hours_per_day or 8)
            if late_policy.deduction_on_late_minutes:
                if period > late_policy.allow_sign_in:
                    res = ((amount / 240)/60) * period
                return res,cnt

            time_ids = self.policy_group_id.late_policy_id.late_policy_ids.sorted(
                key=lambda r: r.from_time, reverse=True)
            for line in time_ids:
                if line.to_time >= period >= line.from_time:
                    flag = True

                    if late_counts[line.id] >= line.apply:
                        if line.action == 'fixed':
                            res = line.amount
                        elif line.action == 'percentage':
                            res = (line.amount / 100) * daily_wage
                        elif line.action == 'days':
                            res = line.amount * daily_wage
                        print('no:', late_counts[line.id], 'period:', period, 'value:', res)

                    if line.ded_late_hours and late_counts[line.id] >= line.apply:
                        res += hour_wage * period /60
            if not flag:
                res = 0
        return res, cnt

    def get_check_out_early(self, period, cnt):
        res = 0
        flag = False
        no = cnt
        if period <= 0:
            return 0, cnt
        # if not self.policy_group_id.late_policy_id:
        #     raise ValidationError(_(
        #         'Please add Late policy to the %s `s contract ' % emp.name))

        check_out_counts = cnt
        emp = self.employee_id
        amount = 0
        check_out_policy = self.policy_group_id.check_out_policy_id
        salary_checkout_rules = check_out_policy.check_out_rule
        for rule in salary_checkout_rules:
            if rule.code == 'BASIC':
                amount += self.wage
            if rule.code == 'HOUS':
                amount += sum(
                    self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'housing').mapped('total'))
            if rule.code == 'TRAN':
                amount += sum(
                    self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'transportation').mapped('total'))
            if rule.code == 'OTHRALLO':
                amount += sum(
                    self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'other').mapped('total'))
        daily_wage = amount / 30
        if check_out_policy.deduction_on_check_minutes:
            if period > check_out_policy.allow_sign_out:
                res = ((amount / 240) / 60) * period
                print('periodsss',period)
                print('ressss',res)
            return res, cnt

        if self.policy_group_id.check_out_policy_id:
            time_ids = self.policy_group_id.check_out_policy_id.check_out_policy_ids.sorted(
                key=lambda r: r.from_time, reverse=True)
            for line in time_ids:
                if line.to_time >= period >= line.from_time:
                    flag = True
                    if check_out_counts[line.id] >= line.apply:
                        if line.action == 'fixed':
                            res = line.amount
                        elif line.action == 'percentage':
                            res = (line.amount / 100) * daily_wage
                        elif line.action == 'days':
                            res = line.amount * daily_wage
            if not flag:
                res = 0
        return res, cnt

    def get_absence(self, cnt):
        res = 0
        flag = False
        no = cnt
        emp = self.employee_id
        # wage = self.wage
        amount = 0
        # daily_wage = wage / 30
        if no <= 0:
            return 0, cnt
        # if not self.policy_group_id.late_policy_id:
        #     raise ValidationError(_(
        #         'Please add Absence policy to the %s `s contract ' % emp.name))
        absent_policy = self.policy_group_id.absent_policy_id
        if absent_policy:
            salary_rules = absent_policy.emp_absent_rules
            for rule in salary_rules:
                if rule.code == 'BASIC':
                    amount += self.wage
                if rule.code == 'HOUS':
                    amount += sum(
                        self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'housing').mapped('total'))
                if rule.code == 'TRAN':
                    amount += sum(
                        self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'transportation').mapped('total'))
                if rule.code == 'OTHRALLO':
                    amount += sum(
                        self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'other').mapped('total'))
            time_ids = self.policy_group_id.absent_policy_id.absent_rulers_line.sorted(
                key=lambda r: r.apply_when, reverse=True)
            daily_wage = amount / 30
            if absent_policy.deduction_on_abs_day:
                res = daily_wage
                return res, cnt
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
        penalties_id = self.policy_group_id.penalties_policy_id
        # if not penalties_id:
        #     raise ValidationError(_(
        #         'Please add Penalties policy to the %s `s contract ' % employee.name))
        penalties = self.env['penalties.deduction'].sudo().search(
            [('employee_id', '=', employee.id),
             ('penalties_id', '=', penalties_id.id),
             ('state', '=', 'approved'),
             ('date', '>=', day_start),
             ('date', '<=', day_end)],
            order="date")
        result = []
        total_amount = 0.0
        amount = 0
        tot_count = len(penalties)
        contracts = employee._get_contracts(day_start, day_end)
        if contracts:
            # wage = contracts[0].wage
            # daily_wage = wage / 30
            salary_rules = penalties_id.deduction_policy_rules
            for rule in salary_rules:
                if rule.code == 'BASIC':
                    amount += self.wage
                if rule.code == 'HOUS':
                    amount += sum(
                        self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'housing').mapped('total'))
                if rule.code == 'TRAN':
                    amount += sum(
                        self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'transportation').mapped('total'))
                if rule.code == 'OTHRALLO':
                    amount += sum(
                        self.allowances_ids.filtered(lambda l: l.allowance_id.type == 'other').mapped('total'))
            daily_wage = amount / 30

            for line in penalties:
                action_type = line.action.action
                amount = line.action.amount
                if action_type == 'fixed':
                    total_amount += amount
                elif action_type == 'percentage':
                    total_amount += daily_wage * (amount / 100)
                elif action_type == 'days':
                    total_amount += daily_wage * amount
            result = [total_amount,tot_count]
            return result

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
            late_counts = {}
            late_amount = 0
            late_dayes = 0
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
                late_policy = self.policy_group_id.late_policy_id

                if work_intervals:
                    if not public_holiday and not leaves:
                        for i, work_interval in enumerate(work_intervals):
                            for j, att_interval in enumerate(
                                    attendance_intervals):
                                if max(work_interval[0], att_interval[0]) < min(
                                        work_interval[1], att_interval[1]):

                                    pl_working_hours = (work_interval[1] - work_interval[0]).seconds / 3600
                                    ac_working_hours = (att_interval[1] - att_interval[0]).seconds / 3600

                                    current_att_interval = att_interval
                                    ac_sign_in = self.convert_date_to_my_tz(date=current_att_interval[0], tz=tz)
                                    acc_sign_in = ac_sign_in + relativedelta(hours=-1)
                                    ac_sign_out = self.convert_date_to_my_tz(date=current_att_interval[1], tz=tz)
                                    print('work_interval[0]',work_interval[0])
                                    print('acc_sign_in',acc_sign_in)
                                    if work_interval[0] < acc_sign_in:
                                        late_in = acc_sign_in - work_interval[0]
                                        float_late = late_in.total_seconds() / 60
                                        if float_late:
                                            if float_late > late_policy.allow_sign_in:
                                                time_ids = late_policy.late_policy_ids.sorted(key=lambda r: r.from_time, reverse=True)
                                                for line in time_ids:
                                                    if line.to_time >= float_late >= line.from_time:
                                                        last_late_lines = late_policy.late_policy_ids.filtered(
                                                            lambda l: l.name == line.name)

                                                        if line.id in late_counts:
                                                            late_counts[line.id] += 1
                                                        else:
                                                            late_counts[line.id] = 1

                                                        if late_policy.repeat_count and late_counts[line.id] > last_late_lines[-1].apply:
                                                            late_counts[line.id] = 1
                                                            print('lllllllllllllll', last_late_lines[-1].apply)

                                                late_cnt += 1
                                                policy_late_amount, late_counts = att_sheet.get_late(float_late, late_counts)
                                                late_amount += policy_late_amount
                                                late_dayes += 1
                                                print('day:',day,'time:',float_late,'policy_late_amount:',policy_late_amount)
            return late_amount, late_dayes

    def get_check_out_attendances(self, emp, from_date, to_date):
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
            check_out_amount = 0
            check_out_dayes = 0
            check_out_cnt = 0
            check_out_counts = {}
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
                check_out_policy = self.policy_group_id.check_out_policy_id

                if work_intervals:
                    if not public_holiday and not leaves:
                        for i, work_interval in enumerate(work_intervals):
                            for j, att_interval in enumerate(
                                    attendance_intervals):
                                if max(work_interval[0], att_interval[0]) < min(
                                        work_interval[1], att_interval[1]):

                                    pl_working_hours = (work_interval[1] - work_interval[0]).seconds / 3600
                                    ac_working_hours = (att_interval[1] - att_interval[0]).seconds / 3600

                                    current_att_interval = att_interval
                                    ac_sign_in = self.convert_date_to_my_tz(date=current_att_interval[0], tz=tz)
                                    ac_sign_out = self.convert_date_to_my_tz(date=current_att_interval[1], tz=tz)
                                    acc_sign_out = ac_sign_out + relativedelta(hours=-1)
                                    print('work_interval[1]',work_interval[1])
                                    print('acc_sign_out',acc_sign_out)
                                    if work_interval[1] > acc_sign_out:
                                        check_out_cnt += 1
                                        check_out = work_interval[1] - acc_sign_out
                                        float_check_out = check_out.total_seconds() / 60
                                        if float_check_out:
                                            if float_check_out > check_out_policy.allow_sign_out:
                                                time_ids = check_out_policy.check_out_policy_ids.sorted(key=lambda r: r.from_time, reverse=True)
                                                for line in time_ids:
                                                    if line.to_time >= float_check_out >= line.from_time:
                                                        check_out_lines = check_out_policy.check_out_policy_ids.filtered(
                                                            lambda l: l.name == line.name)

                                                        if line.id in check_out_counts:
                                                            check_out_counts[line.id] += 1
                                                        else:
                                                            check_out_counts[line.id] = 1

                                                        if check_out_policy.repeat_count and check_out_counts[line.id] > check_out_lines[-1].apply:
                                                            check_out_counts[line.id] = 1
                                                            print('oooooooooooo', check_out_lines[-1].apply)

                                                check_out_cnt += 1
                                                policy_check_amount, check_out_counts = att_sheet.get_check_out_early(float_check_out, check_out_counts)
                                                check_out_amount += policy_check_amount
                                                check_out_dayes += 1
            return check_out_amount, check_out_dayes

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
            unpaid_cnt = 0
            unpaid_amount = 0
            unpaid_dayes = 0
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
                attendance_intervals = self.get_attendance_intervals(emp,
                                                                     day_start,
                                                                     day_end,
                                                                     tz)
                leaves = self._get_emp_leave_intervals(emp, day_start, day_end)
                public_holiday = self.get_public_holiday(date, emp)
                # print('public_holiday', public_holiday)
                if work_intervals:
                    if leaves:
                        calc_in_deduction = leaves[0][2].filtered(lambda l:l.holiday_status_id.calc_in_deduction)
                        if calc_in_deduction:
                            if not attendance_intervals:
                                unpaid_cnt += 1
                                policy_unpaid_amount, unpaid_cnt_cnt = att_sheet.get_absence(unpaid_cnt)
                                unpaid_amount += policy_unpaid_amount
                                unpaid_dayes += 1
                                print('leaves', leaves)

                    if not public_holiday and not leaves:
                        if not attendance_intervals:
                            # print('day', day.strftime("%A"), day)
                            abs_cnt += 1
                            policy_abs_amount, abs_cnt = att_sheet.get_absence(abs_cnt)
                            abs_amount += policy_abs_amount
                            abs_dayes += 1
            return abs_amount, abs_dayes, unpaid_amount, unpaid_dayes

    def get_attendance_days(self, emp, from_date, to_date):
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

            att_dayes = 0
            for day in all_dates:
                day_start = datetime(day.year, day.month, day.day)
                day_end = day_start.replace(hour=23, minute=59,
                                            second=59)
                day_str = str(day.weekday())
                date = day.strftime('%Y-%m-%d')
                attendance_intervals = self.get_attendance_intervals(emp,
                                                                     day_start,
                                                                     day_end,
                                                                     tz)
                if attendance_intervals:
                    att_dayes += 1
            return att_dayes
