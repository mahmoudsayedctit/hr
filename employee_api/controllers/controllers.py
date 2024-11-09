from odoo import http
from odoo.http import request
from datetime import datetime, time
class AuthController(http.Controller):

    @http.route('/api/auth/login', type='json', auth='none', methods=['POST'], csrf=False)
    def login(self, **kwargs):
        db = kwargs.get('db')
        username = kwargs.get('username')
        password = kwargs.get('password')

        if not db or not username or not password:
            return {'error': 'Missing database, username, or password in parameters'}

        try:
            # Authenticate the session with the provided credentials
            request.session.authenticate(db, username, password)
            user = request.env.user

            if user:
                # Return user details if login is successful
                return {
                    'uid': user.id,
                    'name': user.name,
                    'login': user.login,
                    'message': 'Login successful'
                }
            else:
                return {'error': 'Invalid login credentials'}

        except Exception as e:
            return {'error': str(e)}

    def validate_user(self, uid):

        """
        Validate the user ID and return the user if valid.
        """
        if uid:
            user = request.env['res.users'].sudo().browse(uid)
            if user and user.active:
                return user
        return None

class AttendanceController(http.Controller):

    @http.route('/api/attendance/sign_in', type='json', auth='none', methods=['POST'], csrf=False)
    def sign_in(self, **kwargs):


        uid = kwargs.get('uid')  # Get user ID (uid)

        user = AuthController().validate_user(uid)

        if not user:
            return {'error': 'Invalid user ID or user is not active'}

        employee = request.env['hr.employee'].sudo().search([('user_id', '=', user.id)], limit=1)

        if not employee:
            return {'error': 'Employee record not found for the user'}

        attendance = request.env['hr.attendance'].sudo().create({
            'employee_id': employee.id,
            'check_in': datetime.now(),
        })

        return {'message': 'Sign-in successful', 'attendance_id': attendance.id, 'check_in': attendance.check_in}

    @http.route('/api/attendance/sign_out', type='json', auth='none', methods=['POST'], csrf=False)
    def sign_out(self, **kwargs):
        uid = kwargs.get('uid')  # Get user ID (uid)

        user = AuthController().validate_user(uid)

        if not user:
            return {'error': 'Invalid user ID or user is not active'}

        employee = request.env['hr.employee'].sudo().search([('user_id', '=', user.id)], limit=1)

        if not employee:
            return {'error': 'Employee record not found for the user'}

        # Find the latest attendance record where check_out is False
        attendance = request.env['hr.attendance'].sudo().search([
            ('employee_id', '=', employee.id),
            ('check_out', '=', False)
        ], limit=1, order="check_in desc")

        if not attendance:
            return {'error': 'No open attendance record found for sign-out'}

        # Update the check_out time
        attendance.write({
            'check_out': datetime.now(),
        })

        return {'message': 'Sign-out successful', 'attendance_id': attendance.id, 'check_out': attendance.check_out}


    @http.route('/api/attendance/get_all', type='json', auth='none', methods=['POST'], csrf=False)
    def get_all_attendances(self, **kwargs):
        uid = kwargs.get('uid')  # Get user ID (uid)
        employee_ids = kwargs.get('employee_ids')  # Optional: List of employee IDs

        user = AuthController().validate_user(uid)

        if not user:
            return {'error': 'Invalid user ID or user is not active'}

        # Get employee record for the given user
        employee = request.env['hr.employee'].sudo().search([('user_id', '=', user.id)], limit=1)

        if not employee:
            return {'error': 'Employee record not found for the user'}

        # If specific employee IDs are provided, get attendance for those employees
        if employee_ids:
            employees = request.env['hr.employee'].sudo().search([('id', 'in', employee_ids)])
        else:
            # If no employee IDs are provided, get all attendances for the current employee
            employees = [employee]

        # Fetch attendances for the selected employees
        attendances = request.env['hr.attendance'].sudo().search([
            ('employee_id', 'in', [emp.id for emp in employees])
        ])

        # Return the list of attendances
        attendance_data = []
        for attendance in attendances:
            attendance_data.append({
                'attendance_id': attendance.id,
                'employee_id': attendance.employee_id.id,
                'employee_name': attendance.employee_id.name,
                'check_in': attendance.check_in,
                'check_out': attendance.check_out,
            })

        return {'attendances': attendance_data}

    @http.route('/api/attendance/get_all', type='json', auth='none', methods=['POST'], csrf=False)
    def get_all_attendances(self, **kwargs):
        user_ids = kwargs.get('user_ids')  # Get list of user IDs
        from_date_str = kwargs.get('from_date')  # Start date filter (string)
        to_date_str = kwargs.get('to_date')  # End date filter (string)

        # Convert string dates to datetime objects if they exist
        from_date = datetime.strptime(from_date_str, '%Y-%m-%d') if from_date_str else None
        to_date = datetime.strptime(to_date_str, '%Y-%m-%d') if to_date_str else None

        # Adjust the time to cover the entire day if the date filter is present
        if from_date:
            from_date = datetime.combine(from_date, time.min)  # Set to 00:00:00 (start of the day)
        if to_date:
            to_date = datetime.combine(to_date, time.max)  # Set to 23:59:59 (end of the day)

        # If user_ids is an empty list, fetch all employees
        if user_ids == []:
            employees = request.env['hr.employee'].sudo().search([])
        elif user_ids:
            employees = request.env['hr.employee'].sudo().search([('user_id', 'in', user_ids)])
        else:
            return {'error': 'User IDs are required'}

        if not employees:
            return {'error': 'No employees found for the provided user IDs'}

        # Build the domain for attendance search with date filters if applicable
        attendance_domain = [('employee_id', 'in', [emp.id for emp in employees])]
        if from_date:
            attendance_domain.append(('check_in', '>=', from_date))
        if to_date:
            attendance_domain.append(('check_in', '<=', to_date))

        # Fetch attendances for the selected employees
        attendances = request.env['hr.attendance'].sudo().search(attendance_domain)

        # Prepare the response data
        attendance_data = []
        for attendance in attendances:
            attendance_data.append({
                'attendance_id': attendance.id,
                'employee_id': attendance.employee_id.id,
                'employee_name': attendance.employee_id.name,
                'check_in': attendance.check_in,
                'check_out': attendance.check_out,
            })

        return {'attendances': attendance_data}
