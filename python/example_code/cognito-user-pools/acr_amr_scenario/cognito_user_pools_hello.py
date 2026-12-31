# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0

"""
Hello Amazon Cognito User Pools — lists the user pools in your account.

This minimal example connects to Amazon Cognito Identity Provider and lists
the user pools that are available. It confirms that the client is properly
configured and has the necessary permissions.
"""

import boto3
from botocore.exceptions import ClientError


# snippet-start:[python.example_code.cognito-identity-provider.Hello]
def hello_cognito_user_pools() -> None:
    """
    Lists Amazon Cognito user pools using a paginator.
    """
    cognitoidp = boto3.client("cognito-idp")

    print("Hello, Amazon Cognito User Pools! Let's list your user pools:\n")

    try:
        paginator = cognitoidp.get_paginator("list_user_pools")
        page_iterator = paginator.paginate(MaxResults=10)

        user_pools = list()
        for page in page_iterator:
            user_pools.extend(page.get("UserPools", list()))

        if user_pools:
            for pool in user_pools:
                print(f"  Name: {pool['Name']}, ID: {pool['Id']}")
        else:
            print("  No user pools found in this account.")
    except ClientError as err:
        print(
            f"Couldn't list user pools. {err.response['Error']['Code']}: "
            f"{err.response['Error']['Message']}"
        )
        raise


# snippet-end:[python.example_code.cognito-identity-provider.Hello]


if __name__ == "__main__":
    hello_cognito_user_pools()
