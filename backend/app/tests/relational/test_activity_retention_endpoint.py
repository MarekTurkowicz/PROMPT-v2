import pytest
from rest_framework import status
from rest_framework.test import APIClient

from app.access.adapter.outbound.relational_db.models.user import User
from app.organization.adapter.outbound.relational_db.models.organization import Organization

pytestmark = pytest.mark.django_db


def patch_settings(organization: Organization, body: dict[str, object]) -> tuple[int, object]:
    client = APIClient()
    client.force_authenticate(User.objects.create_superuser(email="admin@example.com", password="x"))
    response = client.patch(f"/api/organization/{organization.pk}/settings/", body, format="json")
    organization.refresh_from_db()
    return response.status_code, response.data


@pytest.mark.parametrize("months", [1, None])
def test_sets_activity_retention(months: int | None) -> None:
    organization = Organization.objects.create(name="Org", settings={"activity_retention_months": 3})

    status_code, data = patch_settings(organization, {"activity_retention_months": months})

    assert status_code == status.HTTP_200_OK
    assert isinstance(data, dict)
    assert data["activity_retention_months"] == months
    assert organization.settings["activity_retention_months"] == months


def test_other_settings_keep_activity_retention() -> None:
    organization = Organization.objects.create(name="Org", settings={"activity_retention_months": 3})

    status_code, _data = patch_settings(organization, {"currency": "PLN"})

    assert status_code == status.HTTP_200_OK
    assert organization.settings["activity_retention_months"] == 3


@pytest.mark.parametrize("months", [0, -1, "abc", 1.5])
def test_rejects_invalid_activity_retention(months: object) -> None:
    organization = Organization.objects.create(name="Org")

    status_code, _data = patch_settings(organization, {"activity_retention_months": months})

    assert status_code == status.HTTP_400_BAD_REQUEST
    assert organization.settings == {}
