from django.db.models import Q
from django.db.models.functions import Lower

from app.organization.adapter.outbound.relational_db.mappers.organization_member_mapper import (
    OrganizationMemberMapper,
)
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember as OrganizationMemberModel,
)
from app.organization.core.domain.entities.organization_member import (
    OrganizationMember as OrganizationMemberEntity,
)
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.core.domain.member_list import MemberListItem
from app.organization.core.ports.spi.db.repositories.organization_member_port import (
    OrganizationMemberPort,
)
from app.shared.core.domain.entity_list_page import EntityListPage

_PROFILE_FIELDS = ("email", "phone", "job_title", "avatar_url")


class OrganizationMemberRepository(OrganizationMemberPort):
    def exists(self, organization_id: int, user_id: int) -> bool:
        return OrganizationMemberModel.objects.filter(
            organization_id=organization_id, user_id=user_id
        ).exists()

    def get_by_id(self, member_id: int) -> OrganizationMemberEntity | None:
        try:
            model = OrganizationMemberModel.objects.get(pk=member_id)
        except OrganizationMemberModel.DoesNotExist:
            return None
        return OrganizationMemberMapper.to_entity(model)

    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMemberEntity | None:
        model = OrganizationMemberModel.objects.filter(
            organization_id=organization_id, user_id=user_id
        ).first()
        return None if model is None else OrganizationMemberMapper.to_entity(model)

    def create_obj(self, member_entity: OrganizationMemberEntity) -> OrganizationMemberEntity:
        model = OrganizationMemberMapper.to_model(member_entity)
        model.pk = None
        model.save(force_insert=True)
        return OrganizationMemberMapper.to_entity(model)

    def get_member_page_for_organization(
        self,
        organization_id: int,
        search: str | None,
        status: MemberStatus | None,
        limit: int,
        offset: int,
    ) -> EntityListPage[MemberListItem]:
        queryset = OrganizationMemberModel.objects.filter(organization_id=organization_id)
        if status is not None:
            queryset = queryset.filter(status=status.value)
        # Every word must match some field, so a full name is found although it spans two columns.
        for word in (search or "").split():
            queryset = queryset.filter(
                Q(user__first_name__icontains=word)
                | Q(user__last_name__icontains=word)
                | Q(user__email__icontains=word)
                | Q(email__icontains=word)
                | Q(job_title__icontains=word)
            )
        queryset = queryset.select_related("user").order_by(
            Lower("user__last_name"), Lower("user__first_name"), "id"
        )
        total = queryset.count()
        items = tuple(_list_item(model) for model in queryset[offset : offset + limit])
        return EntityListPage(items=items, total=total)

    def get_by_ids(self, organization_id: int, member_ids: frozenset[int]) -> list[OrganizationMemberEntity]:
        models = OrganizationMemberModel.objects.filter(organization_id=organization_id, pk__in=member_ids)
        return [OrganizationMemberMapper.to_entity(model) for model in models]

    def get_member_item(self, organization_id: int, member_id: int) -> MemberListItem | None:
        model = (
            OrganizationMemberModel.objects.select_related("user")
            .filter(organization_id=organization_id, pk=member_id)
            .first()
        )
        return None if model is None else _list_item(model)

    def update_profile(self, member_entity: OrganizationMemberEntity, fields: frozenset[str]) -> None:
        if member_entity.id is None:
            raise ValueError("Only a saved member has a profile to update.")
        OrganizationMemberModel.objects.filter(
            pk=member_entity.id, organization_id=member_entity.organization_id
        ).update(**{field: getattr(member_entity, field) for field in _PROFILE_FIELDS if field in fields})


def _list_item(model: OrganizationMemberModel) -> MemberListItem:
    return MemberListItem(
        member=OrganizationMemberMapper.to_entity(model),
        first_name=model.user.first_name,
        last_name=model.user.last_name,
        account_email=model.user.email,
    )
