from enum import StrEnum


class PermissionEnum(StrEnum):
    CREATE_ORGANIZATION = "organization.create_organization"
    UPDATE_ORGANIZATION_SETTINGS = "organization.update_organization_settings"
    ADD_ORGANIZATION_MEMBER = "organization.add_organization_member"
    GET_TASK_LIST = "task.get_tasks_list"
    GET_PROJECT_LIST = "project.get_project_list"
    CREATE_PROJECT = "project.create_project"
    GET_ACTIVITY_LIST = "activity.get_activity_list"
    GET_ORGANIZATION_MEMBER_LIST = "organization.get_organization_member_list"
    GET_ORGANIZATION_MEMBER = "organization.get_organization_member"
    UPDATE_MEMBER_PROFILE = "organization.update_member_profile"
    UPDATE_OWN_MEMBER_PROFILE = "organization.update_own_member_profile"
