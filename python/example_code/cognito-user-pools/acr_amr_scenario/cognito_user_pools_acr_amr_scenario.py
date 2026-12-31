# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""
Amazon Cognito User Pools ACR/AMR Scenario
===========================================

This scenario demonstrates how Amazon Cognito User Pools includes OIDC-standard
ACR (Authentication Context Class Reference) and AMR (Authentication Methods
Reference) claims in issued access and ID tokens.

Steps:
  1. Create a user pool with optional MFA and TOTP enabled.
  2. Create an app client with USER_PASSWORD_AUTH, USER_AUTH, and REFRESH_TOKEN flows.
  3. Register and confirm a test user.
  4. Authenticate with password only and inspect ACR/AMR claims.
  5. Set up TOTP MFA for the user.
  6. Re-authenticate with MFA step-up and compare enhanced ACR/AMR claims.
  7. Verify user profile with MFA active.
  8. Clean up all resources.
"""

import logging

import boto3

from cognito_user_pools_acr_amr_wrapper import CognitoAcrAmrWrapper

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

SEPARATOR = "-" * 72


def _ask(prompt: str) -> str:
    """Prompt the user for input and return the stripped response."""
    return input(prompt).strip()


def _press_enter() -> None:
    """Pause until the user presses Enter."""
    input("\nPress Enter to continue...")


def _print_claims(label: str, token_name: str, claims: dict) -> None:
    """Display ACR and AMR claims from decoded token claims."""
    acr = claims.get("acr", "not present")
    amr = claims.get("amr", "not present")
    print(f"\n  {label} — {token_name}:")
    print(f"    acr: {acr}")
    print(f"    amr: {amr}")


# ---------------------------------------------------------------------------
# Scenario
# ---------------------------------------------------------------------------

# snippet-start:[python.example_code.cognito-identity-provider.CognitoAcrAmrScenario]
def run_scenario(wrapper: CognitoAcrAmrWrapper) -> None:
    """
    Runs the ACR/AMR claims demonstration scenario.

    :param wrapper: A CognitoAcrAmrWrapper instance backed by a Cognito IDP client.
    """
    print(SEPARATOR)
    print("Welcome to the Amazon Cognito ACR / AMR Claims Demo")
    print(SEPARATOR)
    print(
        "This scenario demonstrates how Amazon Cognito issues OIDC-standard\n"
        "ACR and AMR claims in tokens, and how step-up authentication works.\n"
    )

    pool_name = "acr-amr-demo-pool"
    client_name = "acr-amr-demo-client"
    test_username = "testuser"
    test_password = "TestPass1!"
    test_email = "testuser@example.com"

    user_pool_id = None
    client_id = None

    try:
        # ---- Phase 1: Setup ------------------------------------------------
        print(SEPARATOR)
        print("Phase 1: Setup — Creating user pool, client, and test user")
        print(SEPARATOR)

        print("\n1. Creating user pool with MFA OPTIONAL and TOTP enabled...")
        pool_data = wrapper.create_user_pool(pool_name)
        user_pool_id = pool_data["Id"]
        print(f"   User pool created: {user_pool_id}")

        print("\n2. Creating app client...")
        client_data = wrapper.create_user_pool_client(client_name)
        client_id = client_data["ClientId"]
        print(f"   App client created: {client_id}")

        print(f"\n3. Registering test user '{test_username}'...")
        wrapper.sign_up_user(test_username, test_password, test_email)
        print(f"   User '{test_username}' registered.")

        print(f"\n4. Admin confirming user '{test_username}'...")
        wrapper.admin_confirm_sign_up(test_username)
        print(f"   User '{test_username}' confirmed.")

        _press_enter()

        # ---- Phase 2: Password-only auth & inspect claims ------------------
        print(SEPARATOR)
        print("Phase 2: Password-Only Authentication")
        print(SEPARATOR)

        print("\n5. Authenticating with USER_PASSWORD_AUTH (password only)...")
        auth_response = wrapper.initiate_auth(test_username, test_password)
        auth_result = auth_response.get("AuthenticationResult", dict())
        access_token = auth_result.get("AccessToken", "")
        id_token = auth_result.get("IdToken", "")
        print("   Authentication successful — tokens received.")

        print("\n6. Decoding tokens to inspect ACR/AMR claims...")
        if access_token:
            access_claims = CognitoAcrAmrWrapper.decode_jwt_claims(access_token)
            _print_claims("Password-only", "AccessToken", access_claims)
        if id_token:
            id_claims = CognitoAcrAmrWrapper.decode_jwt_claims(id_token)
            _print_claims("Password-only", "IdToken", id_claims)

        print(
            "\n   For single-factor (password-only) auth, the AMR claim typically"
            "\n   includes 'pwd' and the ACR indicates a basic assurance level."
        )

        # Save for comparison later.
        single_factor_access_claims = access_claims if access_token else dict()
        single_factor_id_claims = id_claims if id_token else dict()

        _press_enter()

        # ---- Phase 3: Set up TOTP MFA -------------------------------------
        print(SEPARATOR)
        print("Phase 3: Setting Up TOTP MFA")
        print(SEPARATOR)

        print("\n7. Associating a TOTP software token...")
        secret_code = wrapper.associate_software_token(access_token)
        print(f"   TOTP secret code: {secret_code}")
        print(
            "   In a real application this secret would be presented as a QR code."
        )

        totp_code = _ask(
            "\n8. Enter a valid TOTP code from your authenticator app "
            "(or a generated code): "
        )
        status = wrapper.verify_software_token(access_token, totp_code)
        print(f"   Verification status: {status}")

        print("\n9. Setting MFA preference to TOTP...")
        wrapper.set_user_mfa_preference(access_token)
        print("   TOTP is now the preferred MFA method.")

        _press_enter()

        # ---- Phase 4: Step-up auth with MFA --------------------------------
        print(SEPARATOR)
        print("Phase 4: Step-Up Authentication with MFA")
        print(SEPARATOR)

        print("\n10. Re-authenticating (triggers MFA challenge)...")
        mfa_auth_response = wrapper.initiate_auth(test_username, test_password)
        challenge_name = mfa_auth_response.get("ChallengeName", "")
        session = mfa_auth_response.get("Session", "")

        if challenge_name == "SOFTWARE_TOKEN_MFA":
            print(f"   Challenge received: {challenge_name}")
            mfa_code = _ask(
                "\n11. Enter your TOTP code for the MFA challenge: "
            )
            challenge_response = wrapper.respond_to_auth_challenge(
                test_username, session, mfa_code
            )
            mfa_auth_result = challenge_response.get("AuthenticationResult", dict())
            mfa_access_token = mfa_auth_result.get("AccessToken", "")
            mfa_id_token = mfa_auth_result.get("IdToken", "")
            print("   MFA challenge completed — enhanced tokens received.")
        else:
            print(
                f"   Unexpected: no MFA challenge received "
                f"(challenge={challenge_name}). Skipping MFA step."
            )
            mfa_access_token = ""
            mfa_id_token = ""

        # ---- Phase 5: Inspect enhanced claims ------------------------------
        print(SEPARATOR)
        print("Phase 5: Comparing Token Claims")
        print(SEPARATOR)

        mfa_access_claims = dict()
        if mfa_access_token:
            mfa_access_claims = CognitoAcrAmrWrapper.decode_jwt_claims(
                mfa_access_token
            )
            _print_claims("MFA step-up", "AccessToken", mfa_access_claims)
        if mfa_id_token:
            mfa_id_claims = CognitoAcrAmrWrapper.decode_jwt_claims(mfa_id_token)
            _print_claims("MFA step-up", "IdToken", mfa_id_claims)

        print("\n   Comparison with single-factor auth:")
        print(
            f"    Single-factor ACR (access): "
            f"{single_factor_access_claims.get('acr', 'N/A')}"
        )
        print(
            f"    MFA step-up  ACR (access): "
            f"{mfa_access_claims.get('acr', 'N/A')}"
        )
        print(
            f"    Single-factor AMR (access): "
            f"{single_factor_access_claims.get('amr', 'N/A')}"
        )
        print(
            f"    MFA step-up  AMR (access): "
            f"{mfa_access_claims.get('amr', 'N/A')}"
        )
        print(
            "\n   After MFA, the AMR claim includes both 'pwd' and 'mfa'/'otp',"
            "\n   and the ACR claim indicates a higher assurance level."
            "\n   Applications can use these claims for fine-grained authorization."
        )

        _press_enter()

        # ---- Phase 6: Verify user profile ----------------------------------
        print(SEPARATOR)
        print("Phase 6: Verifying User Profile")
        print(SEPARATOR)

        if mfa_access_token:
            print("\n13. Getting user profile with MFA-active token...")
            user_info = wrapper.get_user(mfa_access_token)
            print(f"   Username: {user_info.get('Username')}")
            print(f"   MFA settings: {user_info.get('UserMFASettingList', list())}")
            print(
                f"   Preferred MFA: {user_info.get('PreferredMfaSetting', 'none')}"
            )
            for attr in user_info.get("UserAttributes", list()):
                print(f"   {attr['Name']}: {attr['Value']}")
        else:
            print("   Skipping user profile check (no MFA token available).")

    finally:
        # ---- Phase 7: Cleanup ----------------------------------------------
        print()
        print(SEPARATOR)
        print("Phase 7: Cleanup")
        print(SEPARATOR)

        if user_pool_id:
            print(f"\n14. Deleting test user '{test_username}'...")
            try:
                wrapper.admin_delete_user(test_username)
                print(f"   User '{test_username}' deleted.")
            except Exception as cleanup_err:
                logger.warning("Cleanup: could not delete user: %s", cleanup_err)

        if client_id and user_pool_id:
            print(f"\n15. Deleting app client {client_id}...")
            try:
                wrapper.delete_user_pool_client()
                print(f"   App client {client_id} deleted.")
            except Exception as cleanup_err:
                logger.warning("Cleanup: could not delete client: %s", cleanup_err)

        if user_pool_id:
            print(f"\n16. Deleting user pool {user_pool_id}...")
            try:
                wrapper.delete_user_pool()
                print(f"   User pool {user_pool_id} deleted.")
            except Exception as cleanup_err:
                logger.warning("Cleanup: could not delete pool: %s", cleanup_err)

    print()
    print(SEPARATOR)
    print("Scenario complete.")
    print(SEPARATOR)


# snippet-end:[python.example_code.cognito-identity-provider.CognitoAcrAmrScenario]


def main() -> None:
    """Entry point: sets up logging and runs the ACR/AMR scenario."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    cognito_client = boto3.client("cognito-idp")
    wrapper = CognitoAcrAmrWrapper(cognito_client)
    run_scenario(wrapper)


if __name__ == "__main__":
    main()
