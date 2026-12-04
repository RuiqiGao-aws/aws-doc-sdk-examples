// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0

package com.example.organizations;

import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.organizations.OrganizationsClient;
import software.amazon.awssdk.services.organizations.model.Account;
import software.amazon.awssdk.services.organizations.model.AwsOrganizationsNotInUseException;
import software.amazon.awssdk.services.organizations.model.ListAccountsRequest;
import software.amazon.awssdk.services.organizations.model.ListAccountsResponse;

import java.util.List;

// snippet-start:[organizations.java2.hello.main]
/**
 * Hello AWS Organizations - demonstrates basic connectivity by calling ListAccounts.
 */
public class HelloOrganizations {

    public static void main(String[] args) {
        try (OrganizationsClient organizationsClient = OrganizationsClient.builder()
                .region(Region.US_EAST_1)
                .build()) {
            listAccounts(organizationsClient);
        }
    }

    /**
     * Lists the AWS accounts in the organization and prints their details.
     *
     * @param organizationsClient the Organizations client to use
     */
    public static void listAccounts(OrganizationsClient organizationsClient) {
        try {
            ListAccountsRequest request = ListAccountsRequest.builder().build();
            ListAccountsResponse response = organizationsClient.listAccounts(request);

            List<Account> accounts = response.accounts();
            System.out.println("Hello, AWS Organizations! Your organization contains the following accounts:\n");
            for (Account account : accounts) {
                System.out.printf("  Account: %s (ID: %s, State: %s)%n",
                        account.name(), account.id(), account.stateAsString());
            }
            System.out.printf("%nFound %d account(s) in your organization.%n", accounts.size());

        } catch (AwsOrganizationsNotInUseException e) {
            System.err.println("Your account is not a member of an organization. " +
                    "You must run this example from an account that belongs to an organization.");
            throw e;
        }
    }
}
// snippet-end:[organizations.java2.hello.main]
