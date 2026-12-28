from app.access.adapter.outbound.relational_db.mappers.user_mapper import UserMapper
from app.access.adapter.outbound.relational_db.models.user import User as UserModel
from app.access.core.domain.entities.user import User as UserEntity
from app.access.core.ports.user_port import UserPort
from app.shared.core.domain.entity_list_page import EntityListPage


class UserRepository(UserPort):
    def get_id_by_email(self, email: str) -> int | None:
        normalized = UserModel.objects.normalize_email(email)
        return UserModel.objects.filter(email=normalized).values_list("pk", flat=True).first()

    def get_by_id(self, user_id: int) -> UserEntity | None:
        model = UserModel.objects.filter(pk=user_id).first()
        return None if model is None else UserMapper.to_entity(model)

    def get_list(self, limit: int, offset: int) -> EntityListPage[UserEntity]:
        models = UserModel.objects.order_by("email")
        return EntityListPage(
            items=tuple(UserMapper.to_entity(model) for model in models[offset : offset + limit]),
            total=models.count(),
        )

    def set_active(self, user_id: int, is_active: bool) -> UserEntity | None:
        model = UserModel.objects.filter(pk=user_id).first()
        if model is None:
            return None
        model.is_active = is_active
        model.save(update_fields=["is_active"])
        return UserMapper.to_entity(model)
