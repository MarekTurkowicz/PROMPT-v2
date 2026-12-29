from app.access.adapter.outbound.relational_db.models.user import User
from app.access.core.ports.user_port import UserPort


class UserRepository(UserPort):
    def get_id_by_email(self, email: str) -> int | None:
        normalized = User.objects.normalize_email(email)
        return User.objects.filter(email=normalized).values_list("pk", flat=True).first()
