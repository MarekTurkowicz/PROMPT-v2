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
    GET_COMMENT_LIST = "annotation.get_comment_list"
    CREATE_COMMENT = "annotation.create_comment"
    UPDATE_COMMENT = "annotation.update_comment"
    DELETE_COMMENT = "annotation.delete_comment"
    MODERATE_COMMENTS = "annotation.moderate_comments"
    GET_FUNDING_LIST = "finance.get_funding_list"
    CREATE_FUNDING = "finance.create_funding"
    GET_ATTACHMENT_LIST = "annotation.get_attachment_list"
    CREATE_ATTACHMENT = "annotation.create_attachment"
    DOWNLOAD_ATTACHMENT = "annotation.download_attachment"
    DELETE_ATTACHMENT = "annotation.delete_attachment"
    MODERATE_ATTACHMENTS = "annotation.moderate_attachments"
