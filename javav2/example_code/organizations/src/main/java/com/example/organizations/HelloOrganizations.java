// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0

package com.example.organizations;

// snippet-start:[organizations.java2.hello.main]
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.organizations.OrganizationsClient;
import software.amazon.awssdk.services.organizations.model.Account;
import software.amazon.awssdk.services.organizations.model.AwsOrganizationsNotInUseException;
import software.amazon.awssdk.services.organizations.model.ListAccountsRequest;
import software.amazon.awssdk.services.organizations.model.ListAccountsResponse;
import software.amazon.awssdk.services.organizations.paginators.ListAccountsIterable;

/**
 * Hello AWS Organizations — lists all accounts in your organization.
 *
 * <p>Before running this example, your AWS account must belong to an
 * AWS Organization, and the caller must have the
 * {@code organizations:ListAccounts} permission.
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
     * Lists all accounts in the caller's AWS Organization using the
     * synchronous paginator and prints summary information for each account.
     *
     * @param organizationsClient the Organizations service client
     */
    public static void listAccounts(OrganizationsClient organizationsClient) {
        System.out.println("Hello, AWS Organizations!");
        System.out.println("The accounts in your organization are:\n");

        try {
            ListAccountsRequest request = ListAccountsRequest.builder()
                    .maxResults(20)
                    .build();

            ListAccountsIterable paginator = organizationsClient.listAccountsPaginator(request);

            int accountCount = 0;
            for (ListAccountsResponse page : paginator) {
                for (Account account : page.accounts()) {
                    accountCount++;
                    System.out.println("  Account: " + account.name());
                    System.out.println("      ID: " + account.id());
                    System.out.println("   Email: " + account.email());
                    System.out.println("   State: " + account.statusAsString());
                    System.out.println();
                }
            }

            System.out.println("Found " + accountCount + " account(s) in your organization.");

        } catch (AwsOrganizationsNotInUseException e) {
            System.err.println("Your account is not a member of an organization. "
                    + "Please run this example from an account that belongs to an AWS Organization.");
            throw e;
        }
    }
}
// snippet-end:[organizations.java2.hello.main]
