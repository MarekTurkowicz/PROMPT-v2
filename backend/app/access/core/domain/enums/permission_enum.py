from enum import StrEnum


class PermissionEnum(StrEnum):
    CREATE_ORGANIZATION = "organization.create_organization"
    UPDATE_ORGANIZATION_SETTINGS = "organization.update_organization_settings"
    SEND_ORGANIZATION_INVITATION = "organization.send_organization_invitation"
    GET_TASKS = "task.get_tasks_list"
    GET_ACTIVITY_LIST = "activity.get_activity_list"
