from typing import Any

from rest_framework import serializers

from app.organization.core.domain.value_objects.organization_contacts import (
    ContactPerson,
    OrganizationContacts,
)


class ContactPersonDeserializer(serializers.Serializer[ContactPerson]):
    name = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    email = serializers.EmailField(required=False, allow_null=True, allow_blank=True)
    phone = serializers.CharField(required=False, allow_null=True, allow_blank=True)


class OrganizationContactsDeserializer(serializers.Serializer[OrganizationContacts]):
    main = ContactPersonDeserializer(required=False, allow_null=True)
    billing = ContactPersonDeserializer(required=False, allow_null=True)
    technical = ContactPersonDeserializer(required=False, allow_null=True)


def create_contacts(data: dict[str, Any] | None) -> OrganizationContacts:
    return OrganizationContacts(**{slot: _create_person(person) for slot, person in (data or {}).items()})


def _create_person(data: dict[str, str | None] | None) -> ContactPerson | None:
    filled = {field: value for field, value in (data or {}).items() if value}
    return ContactPerson(**filled) if filled else None
