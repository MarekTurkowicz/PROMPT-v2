from enum import StrEnum


class PermissionEnum(StrEnum):
    CREATE_ORGANIZATION = "organization.create_organization"
    UPDATE_ORGANIZATION_SETTINGS = "organization.update_organization_settings"
    ADD_ORGANIZATION_MEMBER = "organization.add_organization_member"
    GET_TASK_LIST = "task.get_tasks_list"
    GET_PROJECT_LIST = "project.get_project_list"
    CREATE_PROJECT = "project.create_project"
    GET_ACTIVITY_LIST = "activity.get_activity_list"
    GET_FUNDING_LIST = "finance.get_funding_list"
    CREATE_FUNDING = "finance.create_funding"
    GET_FUNDING = "finance.get_funding"
    UPDATE_FUNDING = "finance.update_funding"
    UPDATE_FUNDINGS = "finance.update_fundings"
    GET_TASK_TEMPLATE_LIST = "finance.get_task_template_list"
    CREATE_TASK_TEMPLATE = "finance.create_task_template"
    UPDATE_TASK_TEMPLATE = "finance.update_task_template"
    UPDATE_TASK_TEMPLATES = "finance.update_task_templates"
    DELETE_TASK_TEMPLATES = "finance.delete_task_templates"
    DELETE_FUNDINGS = "finance.delete_fundings"
