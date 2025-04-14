# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).
import binascii

from odoo import fields, http, SUPERUSER_ID, _
from odoo.addons.portal.controllers.mail import _message_post_helper
from odoo import _, http
from odoo.exceptions import AccessError, MissingError
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class ApplicantPortal(CustomerPortal):
    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        partner = request.env.user.partner_id

        Applicant = request.env['hr.applicant']
        if 'applications_count' in counters:
            values['applications_count'] = Applicant.search_count(self._prepare_application_domain()) \
                if Applicant.check_access_rights('read', raise_exception=False) else 0

        return values

    def _prepare_application_domain(self):
        return [
            ('stage_id.state', '=', 'show_portal')
        ]

    @http.route(["/my/apps", "/my/apps/page/<int:page>"],type="http",auth="user",website=True,)
    def portal_my_applications(self, page=1, date_begin=None, date_end=None, sortby=None, filterby=None, **kw):
        values = self._prepare_portal_layout_values()
        Applicant = request.env['hr.applicant']
        domain = [('stage_id.state', '=', 'show_portal')]
        searchbar_sortings = {
            'date': {'label': _('Offer Date'), 'order': 'create_date desc'},
            'job': {'label': _('Job Position'), 'order': 'job_id'},
            'stage': {'label': _('Stage'), 'order': 'stage_id'},
            "update": {
                "label": _("Last Stage Update"),
                "order": "date_last_stage_update desc",
            },
        }
        searchbar_filters = {"all": {"label": _("All"), "domain": []}}
        for stage in request.env["hr.recruitment.stage"].search([]):
            searchbar_filters.update(
                {
                    str(stage.id): {
                        "label": stage.name,
                        "domain": [("stage_id", "=", stage.id)],
                    }
                }
            )

        # default sort by order
        if not sortby:
            sortby = "date"
        order = searchbar_sortings[sortby]["order"]

        # default filter by value
        if not filterby:
            filterby = "all"
        domain += searchbar_filters[filterby]["domain"]

        print("domain",domain)

        # count for pager
        app_count = Applicant.search_count(domain)
        # pager
        pager = portal_pager(
            url="/my/apps",
            url_args={'date_begin': date_begin, 'date_end': date_end, 'sortby': sortby},
            total=app_count,
            page=page,
            step=self._items_per_page,
        )
        # content according to pager and archive selected
        applications = Applicant.search(
            domain, order=order, limit=self._items_per_page, offset=pager["offset"]
        )
        values.update(
            {
                "date": date_begin,
                "applications": applications.sudo(),
                "page_name": "applicant",
                "pager": pager,
                "default_url": "/my/apps",
                "searchbar_sortings": searchbar_sortings,
                "sortby": sortby,
                "searchbar_filters": searchbar_filters,
                "filterby": filterby,
            }
        )
        return request.render("hr_recruitment_portal.portal_my_applicants", values)

    @http.route(["/my/apps/<int:app_id>"], type="http", auth="public", website=True)
    def portal_my_job_offer(self, app_id=None,report_type=None, download=False, access_token=None, **kw):
        try:
            app_sudo = self._document_check_access(
                "hr.applicant", app_id, access_token=access_token
            )
        except (AccessError, MissingError):
            return request.redirect("/my")

        if report_type in ('html', 'pdf', 'text'):
            return self._show_report(model=app_sudo, report_type=report_type, report_ref='hr_recruitment_portal.job_offer_main_report_id', download=download)

        values = self._app_get_page_view_values(app_sudo, **kw)
        print('vaaaaaaaaaaaallles:',values)
        return request.render("hr_recruitment_portal.applicant_portal_template_page", values)

    def _app_get_page_view_values(self, application, **kwargs):
        values = {
            "page_name": "applicant",
            "app": application,
            'action': application._get_portal_return_action(),

        }
        app_records = request.env['hr.applicant'].search([('stage_id.state', '=', 'show_portal')])
        app_ids = app_records.ids
        app_index = app_ids.index(application.id)
        if app_index != 0 and app_ids[app_index - 1]:
            values['prev_record'] = '{}'.format(app_ids[app_index - 1])
        if app_index < len(app_ids) - 1 and app_ids[app_index + 1]:
            values['next_record'] = '{}'.format(app_ids[app_index + 1])


        if kwargs.get("error"):
            values["error"] = kwargs["error"]
        if kwargs.get("warning"):
            values["warning"] = kwargs["warning"]
        if kwargs.get("success"):
            values["success"] = kwargs["success"]

        return values

    @http.route(["/my/apps/download/<int:app_id>"], type="http", auth="public", website=True)
    def DownloadMyReport(self, app_id,access_token=None, **kw):
        app_sudo = self._document_check_access('hr.applicant', app_id, access_token=access_token)
        return self._show_report(model=app_sudo, report_type='pdf', report_ref='hr_recruitment_portal.job_offer_main_report_id', download=True)


    @http.route(["/my/apps/print/<int:app_id>"], type="http", auth="public", website=True)
    def PrintMyReport(self, app_id,access_token=None, **kw):
        app_sudo = self._document_check_access('hr.applicant', app_id, access_token=access_token)
        return self._show_report(model=app_sudo, report_type='pdf', report_ref='hr_recruitment_portal.job_offer_main_report_id', download=False)


    @http.route(['/my/apps/<int:app_id>/accept'], type='http', auth="public", website=True)
    def portal_app_accept(self, app_id, access_token=None, name=None, signature=None):
        print('access_token', access_token)
        # get from query string if not on json param
        access_token = access_token or request.httprequest.args.get('access_token')
        try:
            app_sudo = self._document_check_access('hr.applicant', app_id, access_token=access_token)
            print('yessssssssssssssssss',app_id)
        except (AccessError, MissingError):
            return {'error': _('Invalid order.')}

        if not app_sudo.has_to_be_signed():
            return {'error': _('The application is not in a state requiring applicant signature.')}
        if not signature:
            return {'error': _('Signature is missing.')}

        try:
            app_sudo.write({
                'signed_by': name,
                'signed_on': fields.Datetime.now(),
                'signature': signature,
            })
            request.env.cr.commit()
        except (TypeError, binascii.Error) as e:
            return {'error': _('Invalid signature data.')}
        app_sudo.action_accept()

        pdf = request.env.ref('hr_recruitment_portal.job_offer_main_report_id').with_user(SUPERUSER_ID)._render_qweb_pdf([app_sudo.id])[0]

        _message_post_helper(
            'hr.applicant', app_sudo.id, _('Application signed by %s') % (name,),
            attachments=[('%s.pdf' % app_sudo.name, pdf)],
            **({'token': access_token} if access_token else {}))

        query_string = '&message=sign_ok'
        return {
            'force_refresh': True,
            'redirect_url': app_sudo.get_portal_url(query_string=query_string),
        }

    @http.route(['/my/apps/<int:app_id>/decline'], type='http', auth="public", methods=['POST'], website=True)
    def decline(self, app_id, access_token=None, **post):
        try:
            app_sudo = self._document_check_access('hr.applicant', app_id, access_token=access_token)
        except (AccessError, MissingError):
            return request.redirect('/my')

        message = post.get('decline_message')

        query_string = False
        if app_sudo.has_to_be_signed() and message:
            app_sudo.action_reject()
            _message_post_helper('hr.applicant', app_id, message, **{'token': access_token} if access_token else {})
        else:
            query_string = "&message=cant_reject"

        return request.redirect(app_sudo.get_portal_url(query_string=query_string))

