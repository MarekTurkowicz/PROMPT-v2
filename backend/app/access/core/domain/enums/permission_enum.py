from enum import StrEnum


class PermissionEnum(StrEnum):
    CREATE_ORGANIZATION = "organization.create_organization"
    UPDATE_ORGANIZATION_SETTINGS = "organization.update_organization_settings"
    ADD_ORGANIZATION_MEMBER = "organization.add_organization_member"
    GET_TASK_LIST = "task.get_tasks_list"
    GET_PROJECT_LIST = "project.get_project_list"
    CREATE_PROJECT = "project.create_project"
    GET_ACTIVITY_LIST = "activity.get_activity_list"
    GET_GROUP_LIST = "organization.get_group_list"
    CREATE_GROUP = "organization.create_group"
    UPDATE_GROUP = "organization.update_group"
    DELETE_GROUP = "organization.delete_group"
    ADD_GROUP_MEMBER = "organization.add_group_member"
    REMOVE_GROUP_MEMBER = "organization.remove_group_member"
