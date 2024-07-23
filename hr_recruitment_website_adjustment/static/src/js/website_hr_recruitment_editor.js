/** @odoo-module **/

import { _t } from "@web/core/l10n/translation";
import FormEditorRegistry from "@website/js/form_editor_registry";

FormEditorRegistry.add('apply_job_offer', {
    formFields: [{
        type: 'char',
        required: true,
        name: 'partner_mobile',
        fillWith: 'phone',
        string: 'Mobile',
    },{
        type: 'char',
        modelRequired: true,
        name: 'en_first_name',
        fillWith: 'name',
        string: 'En First Name',
    },{
        type: 'char',
        modelRequired: true,
        name: 'en_sec_name',
        fillWith: 'name',
        string: 'En Second Name',
    },{
        type: 'char',
        modelRequired: true,
        name: 'en_last_name',
        fillWith: 'name',
        string: 'En Last Name',
    },{
        type: 'char',
        modelRequired: true,
        name: 'ar_name',
        fillWith: 'name',
        string: 'Arabic Name',
    },{
        type: 'selection',
        name: 'en_level',
        fillWith: 'name',
        string: 'English Level',
    },{
        type: 'selection',
        name: 'ar_level',
        fillWith: 'name',
        string: 'Arabic Level',
    },{
        type: 'selection',
        name: 'marital_status',
        fillWith: 'name',
        string: 'Arabic Level',
    },{
        type: 'integer',
        name: 'experience_years_no',
        fillWith: 'name',
        string: 'Number Of Years Of Experience',
    },{
        type: 'float',
        name: 'salary_expected',
        fillWith: 'name',
        string: 'Number Of Years Of Experience',
    },{
        type: 'date',
        name: 'birthdate',
        fillWith: 'name',
        string: 'Birth Date',
    },
    ],
    fields: [{
        name: 'type_id',
        type: 'many2one',
        relation: 'hr.recruitment.degree',
        string: _t('Degree'),
    },{
        name: 'country_id',
        type: 'many2one',
        relation: 'res.country',
        string: _t('Nationality'),
    },],
    successPage: '/job-thank-you',
});
