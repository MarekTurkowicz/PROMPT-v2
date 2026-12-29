from app.access.adapter.outbound.relational_db.models.user import User as UserModel
from app.access.core.domain.entities.user import User as UserEntity


class UserMapper:
    @staticmethod
    def to_entity(model: UserModel) -> UserEntity:
        return UserEntity(
            id=model.pk,
            email=model.email,
            first_name=model.first_name,
            last_name=model.last_name,
            is_active=model.is_active,
            is_staff=model.is_staff,
            is_superuser=model.is_superuser,
        )
