# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""
Unit tests for the CognitoAcrAmrWrapper class using botocore.stub.Stubber.

Every AWS call is stubbed; no real AWS credentials are needed.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timezone

import boto3
import pytest
from botocore.stub import Stubber

from cognito_user_pools_acr_amr_wrapper import CognitoAcrAmrWrapper

# ---------------------------------------------------------------------------
# Shared fixture values that satisfy botocore shape constraints
# ---------------------------------------------------------------------------

USER_POOL_ID = "us-east-1_ExAmPlE12"
CLIENT_ID = "1a2b3c4d5e6f7g8h9i0jklmnop"
POOL_NAME = "acr-amr-demo-pool"
CLIENT_NAME = "acr-amr-demo-client"
USERNAME = "testuser"
PASSWORD = "TestPass1!"
EMAIL = "testuser@example.com"
# Access tokens must match pattern [A-Za-z0-9-_=.]+
ACCESS_TOKEN = "eyJraWQiOiJrZXkxIiwiYWxnIjoiSFMyNTYifQ.eyJzdWIiOiIxMjM0NTY3ODkwIn0.fake_signature_value"
SECRET_CODE = "AETQ6XXMDFYMEPFQQ7FD4HKAAAAAAOY3MBXIVRBLRXX3SXLSHHWOA"
TOTP_CODE = "123456"
SESSION_TOKEN = "AYABeCGhqT5A5gUeExample"
NOW = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def cognito_stubber():
    """Create a Cognito IDP client, wrapper, and Stubber."""
    client = boto3.client("cognito-idp", region_name="us-east-1")
    wrapper = CognitoAcrAmrWrapper(client, USER_POOL_ID, CLIENT_ID)
    stubber = Stubber(client)
    return wrapper, stubber, client


# ===== CreateUserPool =====


class TestCreateUserPool:
    def test_create_user_pool_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber
        # Reset pool id so create_user_pool sets it
        wrapper.user_pool_id = None

        stubber.add_response(
            "create_user_pool",
            {
                "UserPool": {
                    "Id": USER_POOL_ID,
                    "Name": POOL_NAME,
                    "CreationDate": NOW,
                    "LastModifiedDate": NOW,
                }
            },
        )
        stubber.add_response(
            "set_user_pool_mfa_config",
            {
                "MfaConfiguration": "OPTIONAL",
                "SoftwareTokenMfaConfiguration": {"Enabled": True},
            },
        )
        stubber.activate()

        result = wrapper.create_user_pool(POOL_NAME)
        assert result["Id"] == USER_POOL_ID
        assert wrapper.user_pool_id == USER_POOL_ID
        stubber.deactivate()

    def test_create_user_pool_error(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber
        wrapper.user_pool_id = None

        stubber.add_client_error(
            "create_user_pool",
            service_error_code="InvalidParameterException",
            service_message="Invalid pool config",
        )
        stubber.activate()

        with pytest.raises(Exception) as exc_info:
            wrapper.create_user_pool(POOL_NAME)
        assert "InvalidParameterException" in str(exc_info.value) or exc_info.type.__name__ == "ClientError"
        stubber.deactivate()


# ===== CreateUserPoolClient =====


class TestCreateUserPoolClient:
    def test_create_user_pool_client_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response(
            "create_user_pool_client",
            {
                "UserPoolClient": {
                    "UserPoolId": USER_POOL_ID,
                    "ClientId": CLIENT_ID,
                    "ClientName": CLIENT_NAME,
                    "CreationDate": NOW,
                    "LastModifiedDate": NOW,
                }
            },
        )
        stubber.activate()

        result = wrapper.create_user_pool_client(CLIENT_NAME)
        assert result["ClientId"] == CLIENT_ID
        assert wrapper.client_id == CLIENT_ID
        stubber.deactivate()

    def test_create_user_pool_client_error(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "create_user_pool_client",
            service_error_code="InvalidParameterException",
            service_message="Unsupported auth flow",
        )
        stubber.activate()

        with pytest.raises(Exception):
            wrapper.create_user_pool_client(CLIENT_NAME)
        stubber.deactivate()


# ===== SignUp =====


class TestSignUp:
    def test_sign_up_user_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response(
            "sign_up",
            {
                "UserConfirmed": False,
                "UserSub": "a1b2c3d4-5678-90ab-cdef-example11111",
            },
        )
        stubber.activate()

        result = wrapper.sign_up_user(USERNAME, PASSWORD, EMAIL)
        assert result["UserSub"] == "a1b2c3d4-5678-90ab-cdef-example11111"
        stubber.deactivate()

    def test_sign_up_user_exists_error(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "sign_up",
            service_error_code="UsernameExistsException",
            service_message="User already exists",
        )
        stubber.activate()

        with pytest.raises(Exception):
            wrapper.sign_up_user(USERNAME, PASSWORD, EMAIL)
        stubber.deactivate()


# ===== AdminConfirmSignUp =====


class TestAdminConfirmSignUp:
    def test_admin_confirm_sign_up_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response("admin_confirm_sign_up", {})
        stubber.activate()

        wrapper.admin_confirm_sign_up(USERNAME)
        stubber.deactivate()

    def test_admin_confirm_sign_up_error(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "admin_confirm_sign_up",
            service_error_code="UserNotFoundException",
            service_message="User not found",
        )
        stubber.activate()

        with pytest.raises(Exception):
            wrapper.admin_confirm_sign_up(USERNAME)
        stubber.deactivate()


# ===== InitiateAuth =====


class TestInitiateAuth:
    def test_initiate_auth_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response(
            "initiate_auth",
            {
                "AuthenticationResult": {
                    "AccessToken": ACCESS_TOKEN,
                    "IdToken": ACCESS_TOKEN,
                    "RefreshToken": ACCESS_TOKEN,
                    "ExpiresIn": 3600,
                    "TokenType": "Bearer",
                },
            },
        )
        stubber.activate()

        result = wrapper.initiate_auth(USERNAME, PASSWORD)
        assert "AuthenticationResult" in result
        assert result["AuthenticationResult"]["AccessToken"] == ACCESS_TOKEN
        stubber.deactivate()

    def test_initiate_auth_error(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "initiate_auth",
            service_error_code="NotAuthorizedException",
            service_message="Incorrect username or password",
        )
        stubber.activate()

        with pytest.raises(Exception):
            wrapper.initiate_auth(USERNAME, PASSWORD)
        stubber.deactivate()


# ===== AssociateSoftwareToken =====


class TestAssociateSoftwareToken:
    def test_associate_software_token_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response(
            "associate_software_token",
            {"SecretCode": SECRET_CODE},
        )
        stubber.activate()

        result = wrapper.associate_software_token(ACCESS_TOKEN)
        assert result == SECRET_CODE
        stubber.deactivate()

    def test_associate_software_token_error(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "associate_software_token",
            service_error_code="NotAuthorizedException",
            service_message="Token expired",
        )
        stubber.activate()

        with pytest.raises(Exception):
            wrapper.associate_software_token(ACCESS_TOKEN)
        stubber.deactivate()


# ===== VerifySoftwareToken =====


class TestVerifySoftwareToken:
    def test_verify_software_token_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response(
            "verify_software_token",
            {"Status": "SUCCESS"},
        )
        stubber.activate()

        result = wrapper.verify_software_token(ACCESS_TOKEN, TOTP_CODE)
        assert result == "SUCCESS"
        stubber.deactivate()

    def test_verify_software_token_error(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "verify_software_token",
            service_error_code="CodeMismatchException",
            service_message="Code mismatch",
        )
        stubber.activate()

        with pytest.raises(Exception):
            wrapper.verify_software_token(ACCESS_TOKEN, TOTP_CODE)
        stubber.deactivate()


# ===== SetUserMFAPreference =====


class TestSetUserMFAPreference:
    def test_set_user_mfa_preference_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response("set_user_mfa_preference", {})
        stubber.activate()

        wrapper.set_user_mfa_preference(ACCESS_TOKEN)
        stubber.deactivate()

    def test_set_user_mfa_preference_error(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "set_user_mfa_preference",
            service_error_code="InvalidParameterException",
            service_message="Invalid MFA settings",
        )
        stubber.activate()

        with pytest.raises(Exception):
            wrapper.set_user_mfa_preference(ACCESS_TOKEN)
        stubber.deactivate()


# ===== RespondToAuthChallenge =====


class TestRespondToAuthChallenge:
    def test_respond_to_auth_challenge_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response(
            "respond_to_auth_challenge",
            {
                "AuthenticationResult": {
                    "AccessToken": ACCESS_TOKEN,
                    "IdToken": ACCESS_TOKEN,
                    "RefreshToken": ACCESS_TOKEN,
                    "ExpiresIn": 3600,
                    "TokenType": "Bearer",
                },
            },
        )
        stubber.activate()

        result = wrapper.respond_to_auth_challenge(
            USERNAME, SESSION_TOKEN, TOTP_CODE
        )
        assert "AuthenticationResult" in result
        stubber.deactivate()

    def test_respond_to_auth_challenge_error(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "respond_to_auth_challenge",
            service_error_code="CodeMismatchException",
            service_message="MFA code incorrect",
        )
        stubber.activate()

        with pytest.raises(Exception):
            wrapper.respond_to_auth_challenge(
                USERNAME, SESSION_TOKEN, TOTP_CODE
            )
        stubber.deactivate()


# ===== GetUser =====


class TestGetUser:
    def test_get_user_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response(
            "get_user",
            {
                "Username": USERNAME,
                "UserAttributes": [
                    {"Name": "sub", "Value": "a1b2c3d4-5678-90ab-cdef-example11111"},
                    {"Name": "email", "Value": EMAIL},
                ],
                "UserMFASettingList": ["SOFTWARE_TOKEN_MFA"],
                "PreferredMfaSetting": "SOFTWARE_TOKEN_MFA",
            },
        )
        stubber.activate()

        result = wrapper.get_user(ACCESS_TOKEN)
        assert result["Username"] == USERNAME
        assert result["PreferredMfaSetting"] == "SOFTWARE_TOKEN_MFA"
        stubber.deactivate()

    def test_get_user_error(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "get_user",
            service_error_code="NotAuthorizedException",
            service_message="Token expired",
        )
        stubber.activate()

        with pytest.raises(Exception):
            wrapper.get_user(ACCESS_TOKEN)
        stubber.deactivate()


# ===== AdminDeleteUser =====


class TestAdminDeleteUser:
    def test_admin_delete_user_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response("admin_delete_user", {})
        stubber.activate()

        wrapper.admin_delete_user(USERNAME)
        stubber.deactivate()

    def test_admin_delete_user_not_found(self, cognito_stubber):
        """UserNotFoundException should be handled gracefully (logged, not re-raised)."""
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "admin_delete_user",
            service_error_code="UserNotFoundException",
            service_message="User not found",
        )
        stubber.activate()

        # Should not raise because the wrapper handles UserNotFoundException
        wrapper.admin_delete_user(USERNAME)
        stubber.deactivate()


# ===== DeleteUserPoolClient =====


class TestDeleteUserPoolClient:
    def test_delete_user_pool_client_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response("delete_user_pool_client", {})
        stubber.activate()

        wrapper.delete_user_pool_client()
        stubber.deactivate()

    def test_delete_user_pool_client_not_found(self, cognito_stubber):
        """ResourceNotFoundException should be handled gracefully."""
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "delete_user_pool_client",
            service_error_code="ResourceNotFoundException",
            service_message="Client not found",
        )
        stubber.activate()

        wrapper.delete_user_pool_client()
        stubber.deactivate()


# ===== DeleteUserPool =====


class TestDeleteUserPool:
    def test_delete_user_pool_success(self, cognito_stubber):
        wrapper, stubber, _ = cognito_stubber

        stubber.add_response("delete_user_pool", {})
        stubber.activate()

        wrapper.delete_user_pool()
        stubber.deactivate()

    def test_delete_user_pool_not_found(self, cognito_stubber):
        """ResourceNotFoundException should be handled gracefully."""
        wrapper, stubber, _ = cognito_stubber

        stubber.add_client_error(
            "delete_user_pool",
            service_error_code="ResourceNotFoundException",
            service_message="Pool not found",
        )
        stubber.activate()

        wrapper.delete_user_pool()
        stubber.deactivate()


# ===== decode_jwt_claims (pure function, no stubbing) =====


class TestDecodeJwtClaims:
    def test_decode_jwt_claims(self):
        """Verify base64url-decoded JWT payload parsing."""
        import base64
        import json

        payload = {"sub": "12345", "acr": "urn:cognito:loa:1", "amr": ["pwd"]}
        encoded = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
        token = f"eyJhbGciOiJIUzI1NiJ9.{encoded}.fakesignature"

        claims = CognitoAcrAmrWrapper.decode_jwt_claims(token)
        assert claims["sub"] == "12345"
        assert claims["acr"] == "urn:cognito:loa:1"
        assert claims["amr"] == ["pwd"]

    def test_decode_jwt_claims_invalid(self):
        with pytest.raises(ValueError):
            CognitoAcrAmrWrapper.decode_jwt_claims("not.a.valid.token.at.all")
