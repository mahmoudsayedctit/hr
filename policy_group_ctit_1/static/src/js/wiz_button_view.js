/** @odoo-module */

import { listView } from "@web/views/list/list_view";
import { registry } from "@web/core/registry";
import { ButtonNearCreateButtonController as Controller } from './add_wiz_button';

export const ButtonNearCreateButtonView = {
    ...listView,
    Controller,
    buttonTemplate: 'policy_group_ctit_1.ButtonNearCreateButtonView.Buttons',
};

registry.category("views").add("wiz_create_button", ButtonNearCreateButtonView);
