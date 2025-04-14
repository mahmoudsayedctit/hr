from odoo import fields, models, api, _
from odoo.exceptions import UserError, ValidationError


class HrLeaveType(models.Model):
    _inherit = 'hr.leave.type'

    calc_in_deduction = fields.Boolean("Calc In Deduction")




class AttendanceLines(models.Model):
    _name = 'attendance.lines'

    hr_payslip_id = fields.Many2one(comodel_name='hr.payslip', string='Payslip', )
    work_entry_type_id = fields.Many2one('hr.work.entry.type', string='Type', required=True, help="The code that can be used in the salary rules")
    name = fields.Char(string='Name', )
    number = fields.Char(string='No Of Days', )
    code = fields.Char(string='Code', related='work_entry_type_id.code')
    amount = fields.Float(string='Value', )
    edit_amount = fields.Float(string='Edit Value', store=True)


class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    attendance_line_ids = fields.One2many(comodel_name='attendance.lines', inverse_name='hr_payslip_id',
                                         string='Attendance Lines')


    def set_approved_overtime_lines(self):
        for rec in self:
            work_entry_obj = self.env['hr.work.entry.type']
            overtime_work_entry = work_entry_obj.search([('code', '=', 'OTATT')])
            if not overtime_work_entry:
                raise ValidationError(_(
                    'Please Add Work Entry Type For Attendance Sheet Overtime With Code OTATT'))
            attendance_line_ids = self.env["attendance.lines"]
            approved_requests = self.env['overtime.request'].search([
                '&', '&', '&', ('state', '=', 'approved'),
                ('employee_id', '=', rec.employee_id.id),
                ('start_date', '>=', rec.date_from),
                ('end_date', '<=', rec.date_to)
            ])
            number_of_days = 0
            amount = 0
            for request in approved_requests:
                approved_lines = request.request_lines.filtered(lambda l: l.is_manager_approved)
                if approved_lines:
                    amount += sum(line.total for line in approved_lines)
                    number_of_days += len(approved_lines)
            overtime_line = {
                'name': "Overtime",
                'work_entry_type_id': overtime_work_entry[0].id,
                'number': number_of_days,
                'amount': amount,
                'hr_payslip_id': rec.id,
            }
            overtime = rec.attendance_line_ids.filtered(lambda l: l.code == 'OTATT')
            if overtime.ids:
                overtime.sudo().write(overtime_line)
            else:
                attendance_line_ids.create(overtime_line)


    def get_late_amount(self):
        for rec in self:
            work_entry_obj = self.env['hr.work.entry.type']
            late_in_work_entry = work_entry_obj.search([('code', '=', 'LAATT')])
            if not late_in_work_entry:
                raise ValidationError(_(
                    'Please Add Work Entry Type For Attendance Sheet Overtime With Code LAATT'))
            attendance_line_ids = self.env["attendance.lines"]
            emp = rec.employee_id
            from_date = rec.date_from
            to_date = rec.date_to
            late_amount, late_dayes = emp.contract_id.get_attendances(emp=emp, from_date=from_date, to_date=to_date)
            if late_amount and late_dayes:
                late_line = {
                    'name': "Late In",
                    'work_entry_type_id': late_in_work_entry[0].id,
                    'number': late_dayes,
                    'amount': late_amount,
                    'hr_payslip_id': rec.id,
                }
                late_in_line = rec.attendance_line_ids.filtered(lambda l: l.code == 'LAATT')
                if late_in_line.ids:
                    late_in_line.sudo().write(late_line)
                else:
                    attendance_line_ids.create(late_line)

    def get_check_out_amount(self):
        for rec in self:
            work_entry_obj = self.env['hr.work.entry.type']
            check_out_work_entry = work_entry_obj.search([('code', '=', 'CHOATT')])
            if not check_out_work_entry:
                raise ValidationError(_(
                    'Please Add Work Entry Type For Attendance Sheet Overtime With Code CHOATT'))
            attendance_line_ids = self.env["attendance.lines"]
            emp = rec.employee_id
            from_date = rec.date_from
            to_date = rec.date_to
            check_out_amount, check_out_dayes = emp.contract_id.get_check_out_attendances(emp=emp, from_date=from_date, to_date=to_date)
            if check_out_amount and check_out_dayes:
                check_line = {
                    'name': "Check Out Early",
                    'work_entry_type_id': check_out_work_entry[0].id,
                    'number': check_out_dayes,
                    'amount': check_out_amount,
                    'hr_payslip_id': rec.id,
                }
                check_out_line = rec.attendance_line_ids.filtered(lambda l: l.code == 'CHOATT')
                if check_out_line.ids:
                    check_out_line.sudo().write(check_line)
                else:
                    attendance_line_ids.create(check_line)

    def get_abs_amount(self):
        for rec in self:
            work_entry_obj = self.env['hr.work.entry.type']
            abs_work_entry = work_entry_obj.search([('code', '=', 'ABSENT')])
            unpaid_work_entry = work_entry_obj.search([('code', '=', 'UNPAID')])
            if not abs_work_entry:
                raise ValidationError(_(
                    'Please Add Work Entry Type For Attendance Sheet Absent With Code ABSENT'))
            if not unpaid_work_entry:
                raise ValidationError(_(
                    'Please Add Work Entry Type For Attendance Sheet Unpaid With Code UNPAID'))
            attendance_line_ids = self.env["attendance.lines"]
            emp = rec.employee_id
            from_date = rec.date_from
            to_date = rec.date_to
            abs_amount, abs_dayes, unpaid_amount, unpaid_dayes = emp.contract_id.get_absence_attendances(emp=emp, from_date=from_date, to_date=to_date)
            if abs_amount and abs_dayes:
                late_line = {
                    'name': "Absence",
                    'work_entry_type_id': abs_work_entry[0].id,
                    'number': abs_dayes,
                    'amount': abs_amount,
                    'hr_payslip_id': rec.id,
                }
                abs_line = rec.attendance_line_ids.filtered(lambda l: l.code == 'ABSENT')
                if abs_line.ids:
                    abs_line.sudo().write(late_line)
                else:
                    attendance_line_ids.create(late_line)
            if unpaid_amount and unpaid_dayes:
                unpaid_line = {
                    'name': "Unpaid Time Off",
                    'work_entry_type_id': unpaid_work_entry[0].id,
                    'number': unpaid_dayes,
                    'amount': unpaid_amount,
                    'hr_payslip_id': rec.id,
                }
                unp_line = rec.attendance_line_ids.filtered(lambda l: l.code == 'UNPAID')
                if unp_line.ids:
                    unp_line.sudo().write(unpaid_line)
                else:
                    attendance_line_ids.create(unpaid_line)

    def get_att_amount(self):
        for rec in self:
            att_entry_type = self.env.ref('hr_work_entry.work_entry_type_attendance')
            attendance_line_ids = self.env["attendance.lines"]
            emp = rec.employee_id
            from_date = rec.date_from
            to_date = rec.date_to
            att_dayes = emp.contract_id.get_attendance_days(emp=emp, from_date=from_date, to_date=to_date)
            if att_dayes:
                wage = emp.contract_id.wage / 30
                att_amount = att_dayes * wage
                att_line = {
                    'name': "Attendance",
                    'work_entry_type_id': att_entry_type.id,
                    'number': att_dayes,
                    'amount': att_amount,
                    'hr_payslip_id': rec.id,
                }
                att_lines = rec.attendance_line_ids.filtered(lambda l: l.code == 'WORK100')
                if att_lines.ids:
                    att_lines.sudo().write(att_line)
                else:
                    attendance_line_ids.create(att_line)

    def _get_penalties_lines(self):
        for rec in self:
            work_entry_obj = self.env['hr.work.entry.type']
            penalties_work_entry = work_entry_obj.search([('code', '=', 'ATTPE')])
            if not penalties_work_entry:
                raise ValidationError(_(
                    'Please Add Work Entry Type For Attendance Sheet Penalties With Code ATTPE'))
            attendance_line_ids = self.env["attendance.lines"]
            emp = rec.employee_id
            from_date = rec.date_from
            to_date = rec.date_to
            result = emp.contract_id.get_penalties(employee=emp, day_start=from_date, day_end=to_date)
            if result:
                penalties = {
                    'name': "Penalties",
                    'work_entry_type_id': penalties_work_entry[0].id,
                    'number': result[1],
                    'amount': result[0],
                    'hr_payslip_id': rec.id,
                }
                penalties_line = rec.attendance_line_ids.filtered(lambda l: l.code == 'ATTPE')
                if penalties_line.ids:
                    penalties_line.sudo().write(penalties)
                else:
                    attendance_line_ids.create(penalties)

    def compute_sheet(self):
        for rec in self:
            rec.get_att_amount()
            rec.get_abs_amount()
            rec.get_late_amount()
            rec.get_check_out_amount()
            rec.set_approved_overtime_lines()
            rec._get_penalties_lines()
        res = super(HrPayslip, self).compute_sheet()

        return res
