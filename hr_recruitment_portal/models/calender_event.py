from odoo import fields, models, api


class CalenderEvent(models.Model):
    _inherit = 'calendar.event'



    # def write(self, values):
    #     # Add code here
    #     ctx = self._context
    #     print(5555555555555555555555555555555)
    #     if ctx.get('active_model') == 'hr.applicant':
    #         active_ids = ctx.get('active_ids',False)
    #         if bool(active_ids):
    #             active_ids_obj = self.env['hr.applicant'].browse(active_ids)
    #             for i in active_ids_obj:
    #                 print('iiiiiiiiii',i)
    #                 i.with_context({'to_update_stage_key':'is_first_interview'}).action_update_stage()
    #     res = super(CalenderEvent, self).write(values)




    @api.model
    def create(self, values):
        # Add code here
        ctx = self._context
        print('ctxctxctx',ctx)
        if ctx.get('active_model') == 'hr.applicant':
            active_ids = ctx.get('active_ids', False)
            if bool(active_ids):
                active_ids_obj = self.env['hr.applicant'].browse(active_ids)
                for i in active_ids_obj:
                    ctx = dict(ctx,from_calendar_wizz=True)
                    i.with_context(ctx).action_update_stage()
        res = super(CalenderEvent, self).create(values)
        return res





class Attendee(models.Model):
    
    _inherit = 'calendar.attendee'
    
    
    
    def _send_mail_to_attendees(self, mail_template, force_send=False):
        ctx = self._context
        to_update_stage_key = ctx.get('to_update_stage_key',False)
        if to_update_stage_key == 'is_first_interview':
            mail_template = self.env.ref('hr_recruitment_portal.first_interview_request_email_template')
        elif to_update_stage_key == 'is_second_interview':
            mail_template = self.env.ref('hr_recruitment_portal.second_interview_request_email_template')
        res = super()._send_mail_to_attendees(mail_template=mail_template,force_send=force_send)
        non_sent_mails = self.env['mail.mail'].sudo().search([('state','=','outgoing')],limit=len(self),order='id desc')
        print('non_sent_mails',non_sent_mails)
        if non_sent_mails.ids:
            for m in non_sent_mails:
                m.auto_delete = False
                m.send()
        return res



