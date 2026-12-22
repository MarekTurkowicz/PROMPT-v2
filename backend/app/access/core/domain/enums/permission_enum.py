from enum import StrEnum


class PermissionEnum(StrEnum):
    CREATE_ORGANIZATION = "organization.create_organization"
    UPDATE_ORGANIZATION_SETTINGS = "organization.update_organization_settings"
    ADD_ORGANIZATION_MEMBER = "organization.add_organization_member"
    GET_TASK_LIST = "task.get_tasks_list"
    GET_TASK_STATUS_LIST = "task.get_task_status_list"
    CREATE_TASK_STATUS = "task.create_task_status"
    UPDATE_TASK_STATUS = "task.update_task_status"
    REORDER_TASK_STATUSES = "task.reorder_task_statuses"
    DELETE_TASK_STATUSES = "task.delete_task_statuses"
    GET_PROJECT_LIST = "project.get_project_list"
    CREATE_PROJECT = "project.create_project"
    GET_ACTIVITY_LIST = "activity.get_activity_list"
    GET_ORGANIZATION_MEMBER_LIST = "organization.get_organization_member_list"
    GET_COMMENT_LIST = "annotation.get_comment_list"
    CREATE_COMMENT = "annotation.create_comment"
    UPDATE_COMMENT = "annotation.update_comment"
    DELETE_COMMENT = "annotation.delete_comment"
    MODERATE_COMMENTS = "annotation.moderate_comments"
