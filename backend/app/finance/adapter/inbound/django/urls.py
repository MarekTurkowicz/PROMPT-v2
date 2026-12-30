from django.urls import path

from app.finance.adapter.inbound.django.funding_view import OrganizationFundingsView
from app.shared.adapter.inbound.django.container import get_container

container = get_container()

urlpatterns = [
    path(
        "organizations/<int:organization_id>/fundings/",
        OrganizationFundingsView.as_view(
            get_organization_funding_list=container.get_organization_funding_list,
            create_funding=container.create_funding,
        ),
        name="get-organization-fundings-list",
    ),
]
