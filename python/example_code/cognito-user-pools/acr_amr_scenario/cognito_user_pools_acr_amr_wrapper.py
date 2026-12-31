# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""
Wrapper class for Amazon Cognito User Pools operations demonstrating the
ACR (Authentication Context Class Reference) and AMR (Authentication Methods
Reference) claims feature.

This module encapsulates the Cognito Identity Provider actions needed to:
- Create and configure user pools with MFA support
- Register and authenticate users
- Set up TOTP-based multi-factor authentication
- Perform step-up authentication and inspect ACR/AMR claims
- Clean up resources
"""

import base64
import json
import logging
from typing import Optional

import boto3
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


# snippet-start:[python.example_code.cognito-identity-provider.CognitoAcrAmrWrapper.decl]
class CognitoAcrAmrWrapper:
    """Encapsulates Amazon Cognito User Pools actions for ACR/AMR demonstration."""

    def __init__(
        self,
        cognito_idp_client: boto3.client,
        user_pool_id: Optional[str] = None,
        client_id: Optional[str] = None,
    ) -> None:
        """
        Initializes the wrapper with a Cognito Identity Provider client.

        :param cognito_idp_client: A Boto3 Amazon Cognito Identity Provider client.
        :param user_pool_id: The ID of an existing Amazon Cognito user pool.
        :param client_id: The ID of a client application registered with the user pool.
        """
        self.cognito_idp_client = cognito_idp_client
        self.user_pool_id = user_pool_id
        self.client_id = client_id

    # snippet-end:[python.example_code.cognito-identity-provider.CognitoAcrAmrWrapper.decl]

    # snippet-start:[python.example_code.cognito-identity-provider.CreateUserPool]
    def create_user_pool(self, pool_name: str) -> dict:
        """
        Creates a new Amazon Cognito user pool with MFA set to OPTIONAL and
        TOTP MFA enabled, supporting ACR/AMR claims.

        :param pool_name: The name for the new user pool.
        :return: A dict containing the user pool details.
        :raises ClientError: If the pool creation fails.
        """
        try:
            response = self.cognito_idp_client.create_user_pool(
                PoolName=pool_name,
                MfaConfiguration="OPTIONAL",
                AutoVerifiedAttributes=["email"],
                Policies={
                    "PasswordPolicy": {
                        "MinimumLength": 8,
                        "RequireUppercase": True,
                        "RequireLowercase": True,
                        "RequireNumbers": True,
                        "RequireSymbols": False,
                    }
                },
                UserPoolTier="ESSENTIALS",
            )
            user_pool = response["UserPool"]
            self.user_pool_id = user_pool["Id"]
            logger.info("Created user pool '%s' with ID %s.", pool_name, self.user_pool_id)

            # Enable TOTP MFA via SetUserPoolMfaConfig after pool creation.
            self.cognito_idp_client.set_user_pool_mfa_config(
                UserPoolId=self.user_pool_id,
                MfaConfiguration="OPTIONAL",
                SoftwareTokenMfaConfiguration={"Enabled": True},
            )
            logger.info("Enabled TOTP MFA on user pool %s.", self.user_pool_id)
            return user_pool
        except ClientError as err:
            if err.response["Error"]["Code"] == "InvalidParameterException":
                logger.error(
                    "Invalid parameters for CreateUserPool: %s",
                    err.response["Error"]["Message"],
                )
            else:
                logger.error(
                    "Couldn't create user pool '%s'. %s: %s",
                    pool_name,
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
            raise

    # snippet-end:[python.example_code.cognito-identity-provider.CreateUserPool]

    # snippet-start:[python.example_code.cognito-identity-provider.CreateUserPoolClient]
    def create_user_pool_client(self, client_name: str) -> dict:
        """
        Creates an app client for the user pool with authentication flows
        that support ACR/AMR demonstrations.

        :param client_name: A descriptive name for the app client.
        :return: A dict containing the app client details.
        :raises ClientError: If client creation fails.
        """
        try:
            response = self.cognito_idp_client.create_user_pool_client(
                UserPoolId=self.user_pool_id,
                ClientName=client_name,
                ExplicitAuthFlows=[
                    "ALLOW_USER_PASSWORD_AUTH",
                    "ALLOW_USER_AUTH",
                    "ALLOW_REFRESH_TOKEN_AUTH",
                ],
                GenerateSecret=False,
            )
            client_data = response["UserPoolClient"]
            self.client_id = client_data["ClientId"]
            logger.info("Created app client '%s' with ID %s.", client_name, self.client_id)
            return client_data
        except ClientError as err:
            if err.response["Error"]["Code"] == "InvalidParameterException":
                logger.error(
                    "Invalid parameters for CreateUserPoolClient: %s",
                    err.response["Error"]["Message"],
                )
            else:
                logger.error(
                    "Couldn't create app client '%s'. %s: %s",
                    client_name,
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
            raise

    # snippet-end:[python.example_code.cognito-identity-provider.CreateUserPoolClient]

    def sign_up_user(self, username: str, password: str, email: str) -> dict:
        """
        Registers a new user in the user pool.

        :param username: The username for the new user.
        :param password: The password for the new user.
        :param email: The email address for the new user.
        :return: The sign-up response.
        :raises ClientError: If sign-up fails.
        """
        try:
            response = self.cognito_idp_client.sign_up(
                ClientId=self.client_id,
                Username=username,
                Password=password,
                UserAttributes=[{"Name": "email", "Value": email}],
            )
            logger.info("User '%s' signed up successfully.", username)
            return response
        except ClientError as err:
            if err.response["Error"]["Code"] == "UsernameExistsException":
                logger.warning("User '%s' already exists.", username)
            else:
                logger.error(
                    "Couldn't sign up user '%s'. %s: %s",
                    username,
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
            raise

    # snippet-start:[python.example_code.cognito-identity-provider.AdminConfirmSignUp]
    def admin_confirm_sign_up(self, username: str) -> None:
        """
        Administratively confirms a user's registration, bypassing email verification.

        :param username: The username to confirm.
        :raises ClientError: If confirmation fails.
        """
        try:
            self.cognito_idp_client.admin_confirm_sign_up(
                UserPoolId=self.user_pool_id,
                Username=username,
            )
            logger.info("Admin confirmed user '%s'.", username)
        except ClientError as err:
            if err.response["Error"]["Code"] == "UserNotFoundException":
                logger.error("User '%s' not found for confirmation.", username)
            else:
                logger.error(
                    "Couldn't confirm user '%s'. %s: %s",
                    username,
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
            raise

    # snippet-end:[python.example_code.cognito-identity-provider.AdminConfirmSignUp]

    def initiate_auth(self, username: str, password: str) -> dict:
        """
        Initiates authentication with USER_PASSWORD_AUTH flow.

        :param username: The username.
        :param password: The user's password.
        :return: The authentication response (may contain tokens or a challenge).
        :raises ClientError: If authentication fails.
        """
        try:
            response = self.cognito_idp_client.initiate_auth(
                AuthFlow="USER_PASSWORD_AUTH",
                ClientId=self.client_id,
                AuthParameters={"USERNAME": username, "PASSWORD": password},
            )
            logger.info("Initiated auth for user '%s'.", username)
            return response
        except ClientError as err:
            if err.response["Error"]["Code"] == "NotAuthorizedException":
                logger.error("Incorrect credentials for user '%s'.", username)
            else:
                logger.error(
                    "Couldn't initiate auth for '%s'. %s: %s",
                    username,
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
            raise

    def associate_software_token(self, access_token: str) -> str:
        """
        Begins TOTP MFA setup by generating a secret key.

        :param access_token: A valid access token for the user.
        :return: The TOTP secret code.
        :raises ClientError: If association fails.
        """
        try:
            response = self.cognito_idp_client.associate_software_token(
                AccessToken=access_token
            )
            secret_code = response["SecretCode"]
            logger.info("TOTP software token associated successfully.")
            return secret_code
        except ClientError as err:
            if err.response["Error"]["Code"] == "NotAuthorizedException":
                logger.error("Access token is invalid or expired for TOTP association.")
            else:
                logger.error(
                    "Couldn't associate software token. %s: %s",
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
            raise

    def verify_software_token(self, access_token: str, user_code: str) -> str:
        """
        Completes TOTP MFA setup by verifying a user-supplied TOTP code.

        :param access_token: A valid access token for the user.
        :param user_code: A TOTP code generated from the secret.
        :return: The verification status ('SUCCESS' or 'ERROR').
        :raises ClientError: If verification fails.
        """
        try:
            response = self.cognito_idp_client.verify_software_token(
                AccessToken=access_token,
                UserCode=user_code,
            )
            status = response["Status"]
            logger.info("Software token verification status: %s.", status)
            return status
        except ClientError as err:
            if err.response["Error"]["Code"] == "CodeMismatchException":
                logger.error("TOTP code does not match. Ensure time is synchronized.")
            else:
                logger.error(
                    "Couldn't verify software token. %s: %s",
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
            raise

    # snippet-start:[python.example_code.cognito-identity-provider.SetUserMFAPreference]
    def set_user_mfa_preference(self, access_token: str) -> None:
        """
        Sets the user's MFA preference to TOTP as the preferred method.

        :param access_token: A valid access token for the user.
        :raises ClientError: If setting MFA preference fails.
        """
        try:
            self.cognito_idp_client.set_user_mfa_preference(
                AccessToken=access_token,
                SoftwareTokenMfaSettings={
                    "Enabled": True,
                    "PreferredMfa": True,
                },
            )
            logger.info("TOTP MFA set as preferred for the user.")
        except ClientError as err:
            if err.response["Error"]["Code"] == "InvalidParameterException":
                logger.error(
                    "Invalid MFA settings: %s", err.response["Error"]["Message"]
                )
            else:
                logger.error(
                    "Couldn't set MFA preference. %s: %s",
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
            raise

    # snippet-end:[python.example_code.cognito-identity-provider.SetUserMFAPreference]

    def respond_to_auth_challenge(
        self,
        username: str,
        session: str,
        mfa_code: str,
    ) -> dict:
        """
        Responds to a SOFTWARE_TOKEN_MFA challenge for step-up authentication.

        :param username: The username.
        :param session: The session token from the challenge.
        :param mfa_code: A valid TOTP code.
        :return: The authentication result with tokens.
        :raises ClientError: If the response fails.
        """
        try:
            response = self.cognito_idp_client.respond_to_auth_challenge(
                ChallengeName="SOFTWARE_TOKEN_MFA",
                ClientId=self.client_id,
                Session=session,
                ChallengeResponses={
                    "USERNAME": username,
                    "SOFTWARE_TOKEN_MFA_CODE": mfa_code,
                },
            )
            logger.info("MFA challenge response successful for user '%s'.", username)
            return response
        except ClientError as err:
            if err.response["Error"]["Code"] == "CodeMismatchException":
                logger.error("MFA code mismatch for user '%s'.", username)
            else:
                logger.error(
                    "Couldn't respond to auth challenge for '%s'. %s: %s",
                    username,
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
            raise

    # snippet-start:[python.example_code.cognito-identity-provider.GetUser]
    def get_user(self, access_token: str) -> dict:
        """
        Retrieves the authenticated user profile and MFA settings.

        :param access_token: A valid access token for the user.
        :return: The user profile information.
        :raises ClientError: If retrieval fails.
        """
        try:
            response = self.cognito_idp_client.get_user(
                AccessToken=access_token,
            )
            logger.info("Retrieved user profile for '%s'.", response.get("Username"))
            return response
        except ClientError as err:
            if err.response["Error"]["Code"] == "NotAuthorizedException":
                logger.error("Access token is invalid or expired for GetUser.")
            else:
                logger.error(
                    "Couldn't get user. %s: %s",
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
            raise

    # snippet-end:[python.example_code.cognito-identity-provider.GetUser]

    # snippet-start:[python.example_code.cognito-identity-provider.AdminDeleteUser]
    def admin_delete_user(self, username: str) -> None:
        """
        Deletes a user from the user pool.

        :param username: The username of the user to delete.
        :raises ClientError: If deletion fails.
        """
        try:
            self.cognito_idp_client.admin_delete_user(
                UserPoolId=self.user_pool_id,
                Username=username,
            )
            logger.info("Deleted user '%s' from pool %s.", username, self.user_pool_id)
        except ClientError as err:
            if err.response["Error"]["Code"] == "UserNotFoundException":
                logger.warning(
                    "User '%s' not found during cleanup; may already be deleted.",
                    username,
                )
            else:
                logger.error(
                    "Couldn't delete user '%s'. %s: %s",
                    username,
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
                raise

    # snippet-end:[python.example_code.cognito-identity-provider.AdminDeleteUser]

    # snippet-start:[python.example_code.cognito-identity-provider.DeleteUserPoolClient]
    def delete_user_pool_client(self) -> None:
        """
        Deletes the app client from the user pool.

        :raises ClientError: If deletion fails.
        """
        try:
            self.cognito_idp_client.delete_user_pool_client(
                UserPoolId=self.user_pool_id,
                ClientId=self.client_id,
            )
            logger.info(
                "Deleted app client %s from pool %s.", self.client_id, self.user_pool_id
            )
        except ClientError as err:
            if err.response["Error"]["Code"] == "ResourceNotFoundException":
                logger.warning(
                    "App client %s not found during cleanup; may already be deleted.",
                    self.client_id,
                )
            else:
                logger.error(
                    "Couldn't delete app client %s. %s: %s",
                    self.client_id,
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
                raise

    # snippet-end:[python.example_code.cognito-identity-provider.DeleteUserPoolClient]

    # snippet-start:[python.example_code.cognito-identity-provider.DeleteUserPool]
    def delete_user_pool(self) -> None:
        """
        Deletes the user pool.

        :raises ClientError: If deletion fails.
        """
        try:
            self.cognito_idp_client.delete_user_pool(
                UserPoolId=self.user_pool_id,
            )
            logger.info("Deleted user pool %s.", self.user_pool_id)
        except ClientError as err:
            if err.response["Error"]["Code"] == "ResourceNotFoundException":
                logger.warning(
                    "User pool %s not found during cleanup; may already be deleted.",
                    self.user_pool_id,
                )
            else:
                logger.error(
                    "Couldn't delete user pool %s. %s: %s",
                    self.user_pool_id,
                    err.response["Error"]["Code"],
                    err.response["Error"]["Message"],
                )
                raise

    # snippet-end:[python.example_code.cognito-identity-provider.DeleteUserPool]

    @staticmethod
    def decode_jwt_claims(token: str) -> dict:
        """
        Decodes the payload of a JWT token (base64url-decoded) without
        signature verification, to inspect ACR and AMR claims.

        :param token: A JWT token string.
        :return: The decoded payload as a dict.
        """
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("Invalid JWT token format.")
        payload = parts[1]
        # Add padding if necessary.
        padding = 4 - len(payload) % 4
        if padding != 4:
            payload += "=" * padding
        decoded_bytes = base64.urlsafe_b64decode(payload)
        return json.loads(decoded_bytes)
