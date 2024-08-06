/** @odoo-module */


import { useService } from "@web/core/utils/hooks";
import { ListController } from "@web/views/list/list_controller";

export class ButtonCreateButtonController extends ListController {
	setup() {
		super.setup();
		this.orm = useService("orm");
		this.actionService = useService("action");
	}

	async onCreateProject() {
		const Result = await this.orm.call('shift.attendance.report.line', 'action_get_attendance', {}); // this one call a python method that we define in the project model
		this.actionService.doAction(Result);
	}

}
