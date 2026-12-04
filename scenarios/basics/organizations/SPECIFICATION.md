# AWS Organizations Hello World Specification

This specification describes a **Hello World** example for AWS Organizations. The example is a single, minimal, standalone program that verifies the Organizations client is configured correctly by calling the `ListAccounts` API and printing the results. This is NOT a scenario — there is no multi-step workflow, no wrapper/service class, and no setup or cleanup of prerequisite resources.

> **DRAFT** — This specification is a draft and may be revised.

### Resources

No additional AWS resources need to be created or configured for this example. The caller's AWS account must already belong to an organization. The call must be made from the organization's management account or from a member account that is a delegated administrator.

### Relevant documentation

- [What is AWS Organizations?](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_introduction.html)
- [ListAccounts API Reference](https://docs.aws.amazon.com/organizations/latest/APIReference/API_ListAccounts.html)
- [AWS Organizations User Guide](https://docs.aws.amazon.com/organizations/latest/userguide/)

### API Actions Used

- [`ListAccounts`](https://docs.aws.amazon.com/organizations/latest/APIReference/API_ListAccounts.html) — Lists all the accounts in the organization.

## Hello Organizations

This program demonstrates the simplest possible interaction with AWS Organizations. It creates an Organizations client, calls `ListAccounts` with no parameters, and prints the name and ID of each account returned. A successful run confirms that:

1. The AWS SDK is installed and configured correctly.
2. The caller's credentials have permission to call Organizations APIs.
3. The caller's account belongs to an organization.

### Operation used

**`ListAccounts`** — Lists all AWS accounts in the organization. This operation requires no input parameters and returns a paginated list of `Account` objects.

### Program behavior

1. Create an AWS Organizations client. Organizations is a global service; the client should target the `us-east-1` region (or the SDK default global endpoint).
2. Call the `ListAccounts` operation. No request parameters are required.
3. For each account in the response, print the account name, account ID, and state (e.g., `ACTIVE`).
4. If the response includes a `NextToken`, note that additional pages of results are available, but the Hello example does not need to paginate — printing the first page is sufficient to prove connectivity.
5. Print a summary message indicating how many accounts were returned.

### Expected output

```
Hello, AWS Organizations! Your organization contains the following accounts:

  Account: Management Account (ID: 111111111111, State: ACTIVE)
  Account: Production Account (ID: 222222222222, State: ACTIVE)
  Account: Development Account (ID: 333333333333, State: ACTIVE)

Found 3 account(s) in your organization.
```

### ListAccounts — API details

- **Request parameters:**
  - `MaxResults` (optional, integer) — Maximum number of items to return (1–20). Not needed for the Hello example.
  - `NextToken` (optional, string) — Pagination token from a previous call. Not needed for the Hello example.
- **Response fields:**
  - `Accounts` — An array of `Account` objects. Each account contains:
    - `Id` (string) — The unique 12-digit account identifier.
    - `Arn` (string) — The ARN of the account.
    - `Name` (string) — The friendly name of the account.
    - `Email` (string) — The email address associated with the account.
    - `State` (string) — The state of the account: `ACTIVE`, `SUSPENDED`, `PENDING_CLOSURE`, or `CLOSED`.
    - `Status` (string) — *Deprecated; will be removed September 9, 2026.* Use `State` instead.
    - `JoinedMethod` (string) — How the account joined: `INVITED` or `CREATED`.
    - `JoinedTimestamp` (number) — When the account joined the organization.
  - `NextToken` — If present, more results are available.

## Errors

| Action | Exception | Handling |
| --- | --- | --- |
| `ListAccounts` | `AWSOrganizationsNotInUseException` | Inform the user that their account is not a member of an organization and they must run this example from an account that belongs to an organization. |

### Additional exceptions (informational)

The `ListAccounts` API may also return the following exceptions. The Hello example should catch the service-level exception type and display its error message:

- **`AccessDeniedException`** — The caller lacks the required IAM permissions (e.g., `organizations:ListAccounts`).
- **`InvalidInputException`** — An invalid parameter value was provided (unlikely in the Hello example since no parameters are passed).
- **`TooManyRequestsException`** — The caller has exceeded the Organizations API rate limit. Retry after a brief delay.
- **`ServiceException`** — An internal Organizations service error. Retry later.

## Metadata

| action / scenario | metadata file | metadata key |
| --- | --- | --- |
| `Organizations Hello` | organizations_metadata.yaml | `organizations_Hello` |
| `ListAccounts` | organizations_metadata.yaml | `organizations_ListAccounts` |
