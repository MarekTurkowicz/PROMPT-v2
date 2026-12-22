from datetime import date

from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.finance.adapter.inbound.django.serializers.create_funding_deserializer import (
    CreateFundingDeserializer,
)
from app.finance.adapter.inbound.django.serializers.delete_fundings_deserializer import (
    DeleteFundingsDeserializer,
)
from app.finance.adapter.inbound.django.serializers.get_organization_funding_list_deserializer import (
    GetOrganizationFundingListDeserializer,
)
from app.finance.adapter.inbound.django.serializers.update_funding_deserializer import (
    UpdateFundingDeserializer,
)
from app.finance.adapter.inbound.django.serializers.update_fundings_deserializer import (
    UpdateFundingsDeserializer,
)
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.funding_bulk_results import SkippedFunding
from app.finance.core.ports.api.create_funding_port import CreateFundingPort
from app.finance.core.ports.api.delete_fundings_port import DeleteFundingsPort
from app.finance.core.ports.api.get_funding_port import GetFundingPort
from app.finance.core.ports.api.get_organization_funding_list_port import (
    GetOrganizationFundingListPort,
)
from app.finance.core.ports.api.queries.get_funding_query import GetFundingQuery
from app.finance.core.ports.api.update_funding_port import UpdateFundingPort
from app.finance.core.ports.api.update_fundings_port import UpdateFundingsPort
from app.shared.adapter.inbound.django.actor import get_actor
from app.shared.core.domain.entity_list_page import EntityListPage


class OrganizationFundingsView(APIView):
    get_organization_funding_list: GetOrganizationFundingListPort = None  # type: ignore[assignment]
    create_funding: CreateFundingPort = None  # type: ignore[assignment]
    update_fundings: UpdateFundingsPort = None  # type: ignore[assignment]
    delete_fundings: DeleteFundingsPort = None  # type: ignore[assignment]

    def get(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = GetOrganizationFundingListDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.create_query(organization_id)
        page = self.get_organization_funding_list.execute(get_actor(request), query)
        return Response(
            _page_payload(page, offset=query.offset, limit=query.limit),
            status=status.HTTP_200_OK,
        )

    def post(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = CreateFundingDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id)
        funding = self.create_funding.execute(get_actor(request), command)
        return Response(_item_payload(funding), status=status.HTTP_201_CREATED)

    def patch(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = UpdateFundingsDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id)
        result = self.update_fundings.execute(get_actor(request), command)
        return Response(
            {
                "updated_funding_ids": list(result.updated_funding_ids),
                "skipped": _skipped_payload(result.skipped),
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request: Request, organization_id: int, *args: object, **kwargs: object) -> Response:
        serializer = DeleteFundingsDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id)
        result = self.delete_fundings.execute(get_actor(request), command)
        return Response(
            {
                "deleted_funding_ids": list(result.deleted_funding_ids),
                "skipped": _skipped_payload(result.skipped),
            },
            status=status.HTTP_200_OK,
        )


class FundingDetailsView(APIView):
    get_funding: GetFundingPort = None  # type: ignore[assignment]
    update_funding: UpdateFundingPort = None  # type: ignore[assignment]

    def get(
        self,
        request: Request,
        organization_id: int,
        funding_id: int,
        *args: object,
        **kwargs: object,
    ) -> Response:
        query = GetFundingQuery(organization_id=organization_id, funding_id=funding_id)
        funding = self.get_funding.execute(get_actor(request), query)
        return Response(_item_payload(funding), status=status.HTTP_200_OK)

    def patch(
        self,
        request: Request,
        organization_id: int,
        funding_id: int,
        *args: object,
        **kwargs: object,
    ) -> Response:
        serializer = UpdateFundingDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, funding_id)
        funding = self.update_funding.execute(get_actor(request), command)
        return Response(_item_payload(funding), status=status.HTTP_200_OK)


def _skipped_payload(skipped: tuple[SkippedFunding, ...]) -> list[dict[str, object]]:
    return [{"funding_id": item.funding_id, "reason": item.reason.value} for item in skipped]


def _page_payload(page: EntityListPage[Funding], **kwargs: object) -> dict[str, object]:
    return {
        "items": [_item_payload(item) for item in page.items],
        "total": page.total,
        **kwargs,
    }


def _item_payload(item: Funding) -> dict[str, object]:
    return {
        "id": item.id,
        "organization_id": item.organization_id,
        "type": item.type.value,
        "name": item.name,
        "funder": item.funder,
        "program": item.program,
        "agreement_number": item.agreement_number,
        # A string keeps the exact amount; a JSON number would go through a float.
        "amount_total": str(item.amount_total),
        "currency": item.currency,
        "start_date": _iso_date(item.start_date),
        "end_date": _iso_date(item.end_date),
        "reporting_deadline": _iso_date(item.reporting_deadline),
        "description": item.description,
    }


def _iso_date(value: date | None) -> str | None:
    return None if value is None else value.isoformat()
