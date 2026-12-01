import pytest
from pydantic import ValidationError

from app.schemas.auth import SignUpRequest
from app.schemas.users import SendVerificationMailRequest, VerifyMailRequest


def test_signup_and_verification_email_require_email() -> None:
    assert SignUpRequest.model_fields["email"].is_required()
    assert SendVerificationMailRequest.model_fields["email"].is_required()

    with pytest.raises(ValidationError):
        SendVerificationMailRequest.model_validate({})


def test_verification_code_is_required_and_must_be_six_digits() -> None:
    email = "student@example.com"

    with pytest.raises(ValidationError):
        VerifyMailRequest.model_validate({"email": email})

    with pytest.raises(ValidationError):
        VerifyMailRequest.model_validate({"email": email, "code": "12345x"})

    request = VerifyMailRequest.model_validate({"email": email, "code": "012345"})
    assert request.code == "012345"
