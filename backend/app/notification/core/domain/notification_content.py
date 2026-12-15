from collections.abc import Mapping


def organization_invite_content(organization_name: str) -> Mapping[str, str]:
    return {
        "title": "Zaproszenie do organizacji",
        "body": f"Zaproszono cię do organizacji {organization_name}.",
    }
