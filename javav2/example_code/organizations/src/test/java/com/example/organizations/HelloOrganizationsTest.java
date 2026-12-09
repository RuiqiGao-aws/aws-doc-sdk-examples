// Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
// SPDX-License-Identifier: Apache-2.0

package com.example.organizations;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import software.amazon.awssdk.services.organizations.OrganizationsClient;
import software.amazon.awssdk.services.organizations.model.Account;
import software.amazon.awssdk.services.organizations.model.AccountState;
import software.amazon.awssdk.services.organizations.model.AwsOrganizationsNotInUseException;
import software.amazon.awssdk.services.organizations.model.ListAccountsRequest;
import software.amazon.awssdk.services.organizations.model.ListAccountsResponse;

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
        ListAccountsResponse response = ListAccountsResponse.builder()
                .accounts(
                        Account.builder()
                                .name("Management Account")
                                .id("111111111111")
                                .state(AccountState.ACTIVE)
                                .build(),
                        Account.builder()
                                .name("Development Account")
                                .id("222222222222")
                                .state(AccountState.ACTIVE)
                                .build()
                )
                .build();

        when(organizationsClient.listAccounts(any(ListAccountsRequest.class))).thenReturn(response);

        assertDoesNotThrow(() -> HelloOrganizations.listAccounts(organizationsClient));
    }

    @Test
    void testListAccountsNotInUseException() {
        when(organizationsClient.listAccounts(any(ListAccountsRequest.class)))
                .thenThrow(AwsOrganizationsNotInUseException.builder()
                        .message("Account is not a member of an organization")
                        .build());

        assertThrows(AwsOrganizationsNotInUseException.class,
                () -> HelloOrganizations.listAccounts(organizationsClient));
    }
}
