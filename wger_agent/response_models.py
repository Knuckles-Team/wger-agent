"""Pydantic response models for the wger account tools.

The account-model record derives from :class:`SecretSafeModel`, whose
validator drops every credential-named field from the input mapping, so a
token, secret or password never reaches a tool result.
"""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator

_SECRET_NAMES = frozenset(
    {
        "token",
        "secret",
        "password",
        "passwd",
        "pwhash",
        "password_hash",
        "authorization",
        "private_key",
        "secret_key",
        "api_key",
        "apikey",
        "access_key",
    }
)
_SECRET_SUFFIXES = (
    "_token",
    "_secret",
    "_password",
    "_passwd",
    "_private_key",
    "_secret_key",
    "_api_key",
    "_access_key",
)


def is_secret_field(name: object) -> bool:
    """True when a field name holds a credential (token, secret, password, key)."""
    lowered = str(name).strip().lower()
    return lowered in _SECRET_NAMES or lowered.endswith(_SECRET_SUFFIXES)


class SecretSafeModel(BaseModel):
    """Base of the account response models.

    A credential field never reaches a tool result: this validator drops
    every secret-named key from the input mapping before the model is built.
    """

    model_config = ConfigDict(extra="allow")

    @model_validator(mode="before")
    @classmethod
    def _drop_secret_fields(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        return {key: value for key, value in data.items() if not is_secret_field(key)}


class AccountModel(SecretSafeModel):
    """The closed account-model record of the wger user system.

    The upstream serves a user's own profile only: it can look up, create
    and disable no other account, and an account appears at the person's
    first sign-in. The record holds exactly these five fields and no user
    list, token or e-mail.
    """

    lookup: bool = Field(
        default=False, description="Another person's account can be looked up."
    )
    create: bool = Field(
        default=False, description="Another person's account can be created."
    )
    disable: bool = Field(
        default=False, description="Another person's account can be disabled."
    )
    provisioning: str = Field(
        default="first_sign_in",
        description="How an account appears: at the person's first sign-in.",
    )
    own_profile_readable: bool = Field(
        default=False,
        description="The caller's own token reads its profile.",
    )
