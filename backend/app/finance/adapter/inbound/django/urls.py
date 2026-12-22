from django.urls import path

from app.finance.adapter.inbound.django.funding_view import (
    FundingDetailsView,
    OrganizationFundingsView,
)
from app.finance.adapter.inbound.django.task_template_view import (
    FundingTaskTemplateDetailsView,
    FundingTaskTemplatesView,
)
from app.shared.adapter.inbound.django.container import get_container

container = get_container()

urlpatterns = [
    path(
        "organizations/<int:organization_id>/fundings/",
        OrganizationFundingsView.as_view(
            get_organization_funding_list=container.get_organization_funding_list,
            create_funding=container.create_funding,
            update_fundings=container.update_fundings,
            delete_fundings=container.delete_fundings,
        ),
        name="get-organization-fundings-list",
    ),
    path(
        "organizations/<int:organization_id>/fundings/<int:funding_id>/",
        FundingDetailsView.as_view(
            get_funding=container.get_funding,
            update_funding=container.update_funding,
        ),
        name="get-funding-details",
    ),
    path(
        "organizations/<int:organization_id>/fundings/<int:funding_id>/templates/",
        FundingTaskTemplatesView.as_view(
            get_task_template_list=container.get_task_template_list,
            create_task_template=container.create_task_template,
            update_task_templates=container.update_task_templates,
            delete_task_templates=container.delete_task_templates,
        ),
        name="get-funding-task-templates-list",
    ),
    path(
        "organizations/<int:organization_id>/fundings/<int:funding_id>/templates/<int:task_template_id>/",
        FundingTaskTemplateDetailsView.as_view(
            update_task_template=container.update_task_template,
        ),
        name="funding-task-template-details",
    ),
]
