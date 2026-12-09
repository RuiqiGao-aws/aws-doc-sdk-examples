# Amazon Data Firehose Hello World Specification

> **DRAFT** — This specification describes a **Hello World** example only. It does NOT include a multi-operation scenario, wrapper/service class, or setup/cleanup of prerequisite resources.

This specification defines a minimal, standalone Hello World program for Amazon Data Firehose. The program proves that the Firehose client is configured correctly by calling the `ListDeliveryStreams` API and printing the result. No Firehose streams need to exist in the account for the example to succeed — an empty list is a valid, successful response.

### Resources

No additional AWS resources are required. The caller needs only valid AWS credentials with the `firehose:ListDeliveryStreams` permission.

### Relevant documentation

- [What is Amazon Data Firehose?](https://docs.aws.amazon.com/firehose/latest/dev/what-is-this-service.html)
- [ListDeliveryStreams API Reference](https://docs.aws.amazon.com/firehose/latest/APIReference/API_ListDeliveryStreams.html)
- [Amazon Data Firehose Key Concepts](https://docs.aws.amazon.com/firehose/latest/dev/what-is-this-service.html)

### API Actions Used

- [`ListDeliveryStreams`](https://docs.aws.amazon.com/firehose/latest/APIReference/API_ListDeliveryStreams.html) — Lists Firehose streams in alphabetical order.

## Hello Amazon Data Firehose

The Hello program demonstrates basic connectivity to Amazon Data Firehose by calling the `ListDeliveryStreams` operation.

### Operation: `ListDeliveryStreams`

This operation lists Firehose streams in the caller's account in alphabetical order. It is a simple, read-only operation that requires no prerequisites — no streams need to exist for the call to succeed.

**Request parameters used:**

| Parameter | Type | Required | Description |
|---|---|---|---|
| `Limit` | Integer | No | Maximum number of Firehose stream names to return. Valid range: 1–10,000. Default: 10. |

> **Note:** The optional `DeliveryStreamType` and `ExclusiveStartDeliveryStreamName` parameters are NOT used in this Hello example. The Hello program simply lists all stream types with the default limit.

**Response fields:**

| Field | Type | Description |
|---|---|---|
| `DeliveryStreamNames` | Array of strings | The names of the Firehose streams in the account (may be empty). Each name is 1–64 characters matching the pattern `[a-zA-Z0-9_.-]+`. |
| `HasMoreDeliveryStreams` | Boolean | Indicates whether additional Firehose streams are available beyond those returned. |

### Hello program flow

1. Create an Amazon Data Firehose client with default configuration (region from environment or config).
2. Call `ListDeliveryStreams` with no parameters (uses defaults).
3. Print a greeting message, e.g., "Hello, Amazon Data Firehose! Your account has N delivery stream(s):".
4. If the response contains delivery stream names, print each name.
5. If the list is empty, print a message such as "No Firehose streams found in this account/region."
6. If `HasMoreDeliveryStreams` is `true`, print a note indicating that additional streams exist beyond those listed.

### Expected output examples

**When streams exist:**
```
Hello, Amazon Data Firehose! Your account has 3 delivery stream(s):
  - my-s3-stream
  - analytics-stream
  - log-delivery-stream
```

**When no streams exist:**
```
Hello, Amazon Data Firehose! Your account has 0 delivery stream(s).
No Firehose streams found in this account/region.
```

## Errors

| Action | Error | Handling |
|---|---|---|
| `ListDeliveryStreams` | `ServiceUnavailableException` | Log the error message and exit. This indicates the Firehose service is temporarily unavailable — advise the user to retry after a brief delay. |

> **Note:** `ListDeliveryStreams` does not define action-specific exceptions in the API reference. The most relevant common error is `ServiceUnavailableException` (HTTP 500), which applies to all Firehose operations. Standard SDK/credential errors (e.g., invalid credentials, missing region) should also be caught and displayed with a helpful message.

## Metadata

| action / scenario | metadata file | metadata key |
|---|---|---|
| `ListDeliveryStreams` | firehose_metadata.yaml | firehose_ListDeliveryStreams |
| `Firehose Hello` | firehose_metadata.yaml | firehose_Hello |
