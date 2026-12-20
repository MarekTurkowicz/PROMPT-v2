from enum import StrEnum


class PermissionEnum(StrEnum):
    CREATE_ORGANIZATION = "organization.create_organization"
    UPDATE_ORGANIZATION_SETTINGS = "organization.update_organization_settings"
    ADD_ORGANIZATION_MEMBER = "organization.add_organization_member"
    GET_TASKS = "task.get_tasks_list"
    GET_ACTIVITY_LIST = "activity.get_activity_list"
