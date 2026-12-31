# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""
Integration test for the ACR/AMR scenario.

Marked with @pytest.mark.integ — runs only after merge against real AWS.
Requires AWS credentials and a TOTP authenticator (or pyotp) for MFA steps.
User input is mocked; cleanup is in a finally block.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
from unittest.mock import patch

import boto3
import pytest

from cognito_user_pools_acr_amr_wrapper import CognitoAcrAmrWrapper
from cognito_user_pools_acr_amr_scenario import run_scenario

logger = logging.getLogger(__name__)


@pytest.mark.integ
def test_acr_amr_scenario_integration():
    """
    Run the full ACR/AMR scenario against real AWS.

    This test requires:
      - Valid AWS credentials with cognito-idp:* permissions
      - The 'pyotp' library installed for automatic TOTP generation

    It mocks user input (the TOTP code prompts and Enter presses) so the
    scenario can run non-interactively.
    """
    cognito_client = boto3.client("cognito-idp")
    wrapper = CognitoAcrAmrWrapper(cognito_client)

    try:
        import pyotp
    except ImportError:
        pytest.skip("pyotp is required for integration testing (pip install pyotp)")

    # We need to intercept the scenario's _ask() calls to supply TOTP codes
    # dynamically. We'll patch input() to handle the prompts.
    totp_secret = None
    call_count = 0

    def mock_input(prompt: str) -> str:
        nonlocal totp_secret, call_count
        call_count += 1
        prompt_lower = prompt.lower()

        if "enter" in prompt_lower and "totp" not in prompt_lower and "mfa" not in prompt_lower:
            # "Press Enter to continue..." prompts
            return ""

        if "totp" in prompt_lower or "mfa" in prompt_lower or "authenticator" in prompt_lower:
            if totp_secret is None:
                pytest.fail("TOTP secret not captured before code was requested.")
            totp = pyotp.TOTP(totp_secret)
            return totp.now()

        # Default: just press enter
        return ""

    # Monkey-patch the wrapper's associate_software_token to capture the secret
    original_associate = wrapper.associate_software_token

    def patched_associate(access_token: str) -> str:
        nonlocal totp_secret
        secret = original_associate(access_token)
        totp_secret = secret
        return secret

    wrapper.associate_software_token = patched_associate

    try:
        with patch("builtins.input", side_effect=mock_input):
            run_scenario(wrapper)
    finally:
        # Ensure cleanup even if the scenario fails midway.
        # The scenario's own finally block handles resource cleanup,
        # but we add a safety net here.
        if wrapper.user_pool_id:
            try:
                wrapper.admin_delete_user("testuser")
            except Exception:
                pass
            try:
                wrapper.delete_user_pool_client()
            except Exception:
                pass
            try:
                wrapper.delete_user_pool()
            except Exception:
                pass
