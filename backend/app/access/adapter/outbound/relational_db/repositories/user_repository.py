from app.access.adapter.outbound.relational_db.models.user import User
from app.access.core.ports.user_port import UserPort
from app.shared.core.domain.value_objects.email import Email


class UserRepository(UserPort):
    def get_id_by_email(self, email: Email) -> int | None:
        return User.objects.filter(email=email.value).values_list("pk", flat=True).first()
