// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0

package com.example.organizations;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import software.amazon.awssdk.services.organizations.OrganizationsClient;
import software.amazon.awssdk.services.organizations.model.Account;
import software.amazon.awssdk.services.organizations.model.AccountStatus;
import software.amazon.awssdk.services.organizations.model.AwsOrganizationsNotInUseException;
import software.amazon.awssdk.services.organizations.model.ListAccountsRequest;
import software.amazon.awssdk.services.organizations.model.ListAccountsResponse;
import software.amazon.awssdk.services.organizations.paginators.ListAccountsIterable;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;

@ExtendWith(MockitoExtension.class)
class HelloOrganizationsTest {

    @Mock
    private OrganizationsClient organizationsClient;

    @Test
    void testListAccountsSuccess() {
        // Build two pages of responses to exercise pagination.
        Account account1 = Account.builder()
                .name("Management Account")
                .id("111111111111")
                .email("management@example.com")
                .status(AccountStatus.ACTIVE)
                .build();

        Account account2 = Account.builder()
                .name("Development Account")
                .id("222222222222")
                .email("dev@example.com")
                .status(AccountStatus.ACTIVE)
                .build();

        ListAccountsResponse firstPage = ListAccountsResponse.builder()
                .accounts(account1)
                .nextToken("token1")
                .build();

        ListAccountsResponse secondPage = ListAccountsResponse.builder()
                .accounts(account2)
                .build();

        // Stub the paginator: return a real ListAccountsIterable backed by the mock client.
        ListAccountsRequest seedRequest = ListAccountsRequest.builder()
                .maxResults(20)
                .build();

        when(organizationsClient.listAccountsPaginator(any(ListAccountsRequest.class)))
                .thenReturn(new ListAccountsIterable(organizationsClient, seedRequest));

        // Stub the underlying listAccounts call: first call returns page 1 (with nextToken),
        // second call returns page 2 (no nextToken).
        when(organizationsClient.listAccounts(any(ListAccountsRequest.class)))
                .thenReturn(firstPage, secondPage);

        assertDoesNotThrow(() -> HelloOrganizations.listAccounts(organizationsClient));
    }

    @Test
    void testListAccountsThrowsWhenNotInOrganization() {
        AwsOrganizationsNotInUseException exception = AwsOrganizationsNotInUseException.builder()
                .message("Account is not a member of an organization.")
                .build();

        when(organizationsClient.listAccountsPaginator(any(ListAccountsRequest.class)))
                .thenThrow(exception);

        assertThrows(AwsOrganizationsNotInUseException.class,
                () -> HelloOrganizations.listAccounts(organizationsClient));
    }
}
