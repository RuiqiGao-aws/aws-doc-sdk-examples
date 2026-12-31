# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""
Unit tests for the cognito_user_pools_hello.py Hello program using
botocore.stub.Stubber. Every AWS call is stubbed.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timezone
from unittest.mock import patch

import boto3
import pytest
from botocore.stub import Stubber

NOW = datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc)


class TestHelloCognitoUserPools:
    def test_hello_lists_pools(self, capsys):
        """Verify hello prints user pool names when pools exist."""
        client = boto3.client("cognito-idp", region_name="us-east-1")
        stubber = Stubber(client)

        stubber.add_response(
            "list_user_pools",
            {
                "UserPools": [
                    {
                        "Id": "us-east-1_ExAmPlE12",
                        "Name": "my-test-pool",
                        "CreationDate": NOW,
                        "LastModifiedDate": NOW,
                    }
                ]
            },
            {"MaxResults": 10},
        )
        stubber.activate()

        with patch("cognito_user_pools_hello.boto3") as mock_boto3:
            mock_boto3.client.return_value = client
            from cognito_user_pools_hello import hello_cognito_user_pools

            hello_cognito_user_pools()

        captured = capsys.readouterr()
        assert "my-test-pool" in captured.out
        assert "us-east-1_ExAmPlE12" in captured.out
        stubber.deactivate()

    def test_hello_no_pools(self, capsys):
        """Verify hello prints a 'no pools found' message when empty."""
        client = boto3.client("cognito-idp", region_name="us-east-1")
        stubber = Stubber(client)

        stubber.add_response(
            "list_user_pools",
            {"UserPools": []},
            {"MaxResults": 10},
        )
        stubber.activate()

        with patch("cognito_user_pools_hello.boto3") as mock_boto3:
            mock_boto3.client.return_value = client
            from cognito_user_pools_hello import hello_cognito_user_pools

            hello_cognito_user_pools()

        captured = capsys.readouterr()
        assert "No user pools found" in captured.out
        stubber.deactivate()

    def test_hello_error(self):
        """Verify hello raises when Cognito returns an error."""
        client = boto3.client("cognito-idp", region_name="us-east-1")
        stubber = Stubber(client)

        stubber.add_client_error(
            "list_user_pools",
            service_error_code="AccessDeniedException",
            service_message="Access denied",
        )
        stubber.activate()

        with patch("cognito_user_pools_hello.boto3") as mock_boto3:
            mock_boto3.client.return_value = client
            from cognito_user_pools_hello import hello_cognito_user_pools

            with pytest.raises(Exception):
                hello_cognito_user_pools()

        stubber.deactivate()
