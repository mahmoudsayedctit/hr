/** @odoo-module */

import { listView } from "@web/views/list/list_view";
import { registry } from "@web/core/registry";
import { ButtonCreateButtonController as Controller } from './add_wiz_button';

export const ButtonNearCreateButtonView = {
    ...listView,
    Controller,
    buttonTemplate: 'shift_policy_group_ctit.ButtonNearCreateButtonView.Buttons',
};

registry.category("views").add("wiz_create_shift_button", ButtonNearCreateButtonView);
