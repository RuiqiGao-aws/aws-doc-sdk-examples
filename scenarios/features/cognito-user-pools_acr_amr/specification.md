# Amazon Cognito User Pools ACR AMR Specification

This is a DRAFT specification for a code example scenario demonstrating the new ACR (Authentication Context Class Reference) and AMR (Authentication Methods Reference) claims feature in Amazon Cognito User Pools. The scenario shows how to configure a user pool with multi-factor authentication, authenticate users through progressive authentication steps, and inspect the resulting tokens for OIDC-standard ACR and AMR claims. It also demonstrates step-up authentication, where an application can request a higher level of authentication assurance through existing Cognito authentication APIs.

This specification is language-agnostic and does not reference any specific SDK or programming language.

### Resources

- An AWS account with permissions to create and manage Amazon Cognito User Pools
- IAM credentials with permissions for `cognito-idp:*` operations used in the scenario
- A TOTP authenticator application (for MFA setup during testing)

### Relevant documentation

- [What is Amazon Cognito?](https://docs.aws.amazon.com/cognito/latest/developerguide/what-is-amazon-cognito.html)
- [Amazon Cognito User Pools](https://docs.aws.amazon.com/cognito/latest/developerguide/cognito-user-pools.html)
- [Understanding user pool JSON web tokens (JWTs)](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-tokens-with-identity-providers.html)
- [Understanding the access token](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-using-the-access-token.html)
- [Adding MFA to a user pool](https://docs.aws.amazon.com/cognito/latest/developerguide/user-pool-settings-mfa.html)
- [TOTP software token MFA](https://docs.aws.amazon.com/cognito/latest/developerguide/user-pool-settings-mfa-totp.html)
- [Authentication with Amazon Cognito user pools](https://docs.aws.amazon.com/cognito/latest/developerguide/amazon-cognito-user-pools-authentication-flow.html)
- [CreateUserPool API Reference](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_CreateUserPool.html)
- [InitiateAuth API Reference](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_InitiateAuth.html)
- [RespondToAuthChallenge API Reference](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_RespondToAuthChallenge.html)

### API Actions Used

- [CreateUserPool](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_CreateUserPool.html) - Creates a new user pool with MFA configuration to support ACR/AMR claims
- [CreateUserPoolClient](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_CreateUserPoolClient.html) - Creates an app client for the user pool with appropriate authentication flows enabled
- [SignUp](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_SignUp.html) - Registers a new user in the user pool
- [AdminConfirmSignUp](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_AdminConfirmSignUp.html) - Administratively confirms a user registration
- [InitiateAuth](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_InitiateAuth.html) - Initiates authentication for a user; the resulting tokens contain ACR and AMR claims
- [AssociateSoftwareToken](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_AssociateSoftwareToken.html) - Begins TOTP MFA setup for a user by generating a secret key
- [VerifySoftwareToken](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_VerifySoftwareToken.html) - Completes TOTP MFA setup by verifying a TOTP code
- [SetUserMFAPreference](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_SetUserMFAPreference.html) - Sets the user MFA preference to enable TOTP as the preferred method
- [RespondToAuthChallenge](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_RespondToAuthChallenge.html) - Responds to an MFA challenge during authentication for step-up authentication
- [GetUser](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_GetUser.html) - Retrieves the authenticated user profile and MFA settings
- [AdminDeleteUser](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_AdminDeleteUser.html) - Deletes a user from the user pool during cleanup
- [DeleteUserPoolClient](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_DeleteUserPoolClient.html) - Deletes the app client during cleanup
- [DeleteUserPool](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_DeleteUserPool.html) - Deletes the user pool during cleanup

## Hello Amazon Cognito User Pools

A simple introductory example that demonstrates connecting to Amazon Cognito User Pools and listing available user pools in the account. This confirms that the client is properly configured and has the necessary permissions to interact with the service.

- Call the `ListUserPools` action with a `MaxResults` parameter.
- Display the names and IDs of the returned user pools.
- If no user pools exist, display a message indicating that none were found.

## Scenario

This scenario demonstrates how Amazon Cognito User Pools now includes OIDC-standard ACR (Authentication Context Class Reference) and AMR (Authentication Methods Reference) claims in issued access and ID tokens. It walks through creating a user pool with MFA enabled, registering and authenticating a user, setting up TOTP-based multi-factor authentication, performing step-up authentication via existing authentication APIs, and inspecting the resulting tokens for ACR and AMR claims.

The ACR claim indicates the level of authentication assurance achieved during sign-in (for example, whether multi-factor authentication was completed). The AMR claim lists the authentication methods that were used (for example, password and TOTP). Together, these claims allow applications to make fine-grained authorization decisions based on how a user authenticated, enabling step-up authentication patterns where sensitive operations require a higher assurance level.

### Setup

1. **Create a User Pool with MFA enabled**
   Call `CreateUserPool` with the following configuration:
   - `PoolName`: A descriptive name for the test user pool (e.g., "acr-amr-demo-pool")
   - `MfaConfiguration`: Set to "OPTIONAL" to allow both single-factor and multi-factor authentication (this enables observing different ACR/AMR values)
   - `AutoVerifiedAttributes`: Include "email" for automatic email verification
   - `Policies.PasswordPolicy`: Configure minimum password requirements (e.g., MinimumLength=8, RequireUppercase=true, RequireLowercase=true, RequireNumbers=true)
   - `UserPoolTier`: Set to "ESSENTIALS" or higher (required for USER_AUTH flow support)
   - Record the returned `UserPoolId` for subsequent operations.

2. **Create an App Client**
   Call `CreateUserPoolClient` with:
   - `UserPoolId`: The ID from step 1
   - `ClientName`: A descriptive name (e.g., "acr-amr-demo-client")
   - `ExplicitAuthFlows`: Include "ALLOW_USER_PASSWORD_AUTH", "ALLOW_USER_AUTH", and "ALLOW_REFRESH_TOKEN_AUTH"
   - `GenerateSecret`: Set to false (for simplicity in non-confidential client testing)
   - Record the returned `ClientId` for subsequent operations.

3. **Register a Test User**
   Call `SignUp` with:
   - `ClientId`: The app client ID from step 2
   - `Username`: A test username (e.g., "testuser")
   - `Password`: A password meeting the pool policy requirements
   - `UserAttributes`: Include email attribute (e.g., Name="email", Value="testuser@example.com")

4. **Confirm the Test User**
   Call `AdminConfirmSignUp` with:
   - `UserPoolId`: The user pool ID from step 1
   - `Username`: The test username from step 3
   - This administratively confirms the user, bypassing email verification for testing.

### Authenticate with Password Only and Inspect ACR/AMR Claims

5. **Initiate Password-Only Authentication**
   Call `InitiateAuth` with:
   - `AuthFlow`: "USER_PASSWORD_AUTH"
   - `ClientId`: The app client ID
   - `AuthParameters`: Include USERNAME and PASSWORD
   - The response contains `AuthenticationResult` with `AccessToken` and `IdToken`.

6. **Decode and Inspect Token Claims**
   Decode the returned `AccessToken` and `IdToken` (base64url-decoded JWT payloads):
   - Locate the `amr` claim, which lists the authentication methods used. For a password-only sign-in, this should include "pwd" (password).
   - Locate the `acr` claim, which indicates the authentication context class. For single-factor authentication, this indicates a lower assurance level (e.g., "urn:amazon:cognito:acr:basic" or equivalent OIDC ACR value).
   - Display both claims to the user, explaining what each value means.

### Set Up TOTP MFA for the User

7. **Associate a TOTP Software Token**
   Call `AssociateSoftwareToken` with:
   - `AccessToken`: The access token from step 5
   - The response contains a `SecretCode` which would be used to configure a TOTP authenticator app.
   - Display the secret code (in a real application, this would be presented as a QR code).

8. **Verify the Software Token**
   Call `VerifySoftwareToken` with:
   - `AccessToken`: The access token from step 5
   - `UserCode`: A valid TOTP code generated from the secret (for testing, this requires generating a TOTP from the secret code)
   - Confirm the response `Status` is "SUCCESS".

9. **Set MFA Preference to TOTP**
   Call `SetUserMFAPreference` with:
   - `AccessToken`: The access token from step 5
   - `SoftwareTokenMfaSettings`: Set Enabled=true and PreferredMfa=true
   - This ensures subsequent authentications will challenge for TOTP.

### Perform Step-Up Authentication with MFA and Inspect Enhanced ACR/AMR Claims

10. **Initiate Authentication (Triggers MFA Challenge)**
    Call `InitiateAuth` with:
    - `AuthFlow`: "USER_PASSWORD_AUTH"
    - `ClientId`: The app client ID
    - `AuthParameters`: Include USERNAME and PASSWORD
    - Because TOTP MFA is now enabled, the response contains:
      - `ChallengeName`: "SOFTWARE_TOKEN_MFA"
      - `Session`: An encrypted session token for the next step
      - `ChallengeParameters`: Parameters for the MFA challenge

11. **Respond to the MFA Challenge (Step-Up Authentication)**
    Call `RespondToAuthChallenge` with:
    - `ChallengeName`: "SOFTWARE_TOKEN_MFA"
    - `ClientId`: The app client ID
    - `Session`: The session from step 10
    - `ChallengeResponses`: Include USERNAME and SOFTWARE_TOKEN_MFA_CODE (a valid TOTP code)
    - The response contains `AuthenticationResult` with `AccessToken` and `IdToken` that reflect the completed MFA step-up.

12. **Decode and Compare Enhanced Token Claims**
    Decode the new `AccessToken` and `IdToken`:
    - The `amr` claim now includes both "pwd" (password) and "mfa" or "otp" (indicating TOTP was completed), reflecting the full authentication methods chain.
    - The `acr` claim now indicates a higher assurance level compared to step 6, reflecting that multi-factor authentication was successfully completed.
    - Display both claims side-by-side with the earlier single-factor claims to highlight the difference.
    - Explain how applications can use these claims for authorization decisions (e.g., requiring a higher ACR value for sensitive operations).

13. **Verify User Profile with MFA Active**
    Call `GetUser` with:
    - `AccessToken`: The new access token from step 11
    - Confirm the response shows the user attributes and that MFA is active.
    - Display the user MFA configuration.

### Cleanup

14. **Delete the Test User**
    Call `AdminDeleteUser` with:
    - `UserPoolId`: The user pool ID
    - `Username`: The test username

15. **Delete the App Client**
    Call `DeleteUserPoolClient` with:
    - `UserPoolId`: The user pool ID
    - `ClientId`: The app client ID

16. **Delete the User Pool**
    Call `DeleteUserPool` with:
    - `UserPoolId`: The user pool ID

### Outcome

Upon successful completion, the scenario demonstrates:
- How Amazon Cognito User Pools now includes OIDC-standard ACR and AMR claims in issued tokens.
- The difference in ACR/AMR claim values between single-factor (password-only) and multi-factor (password + TOTP) authentication.
- How step-up authentication works: an application can initially authenticate with password only, then later re-authenticate with MFA to obtain tokens with a higher assurance level.
- How applications can inspect ACR/AMR claims in JWT tokens to make fine-grained authorization decisions based on the authentication context and methods used.

## Errors

| Action | Exception | Handling |
|--------|-----------|----------|
| CreateUserPool | InvalidParameterException | Occurs when invalid configuration parameters are provided (e.g., invalid MFA settings). Validate pool configuration before calling. Display specific parameter error to the user. |
| CreateUserPoolClient | InvalidParameterException | Occurs when the app client configuration is invalid (e.g., unsupported auth flows). Verify auth flow values and retry with corrected parameters. |
| SignUp | UsernameExistsException | Occurs when the username is already registered. Prompt the user to choose a different username or proceed with the existing account. |
| AdminConfirmSignUp | UserNotFoundException | Occurs when the specified username does not exist in the user pool. Verify the username matches the one used during sign-up. |
| InitiateAuth | NotAuthorizedException | Occurs when the credentials are incorrect or the user is not confirmed. Verify the username/password and user confirmation status. |
| AssociateSoftwareToken | NotAuthorizedException | Occurs when the access token is invalid or expired, or does not include the required aws.cognito.signin.user.admin scope. Re-authenticate to obtain a fresh access token. |
| VerifySoftwareToken | CodeMismatchException | Occurs when the provided TOTP code does not match the expected code. Ensure the authenticator time is synchronized and retry with a fresh code. |
| SetUserMFAPreference | InvalidParameterException | Occurs when the MFA settings are invalid (e.g., enabling a method not configured on the pool). Verify pool MFA configuration first. |
| RespondToAuthChallenge | CodeMismatchException | Occurs when the MFA code provided in the challenge response is incorrect. Retry with a valid TOTP code. |
| GetUser | NotAuthorizedException | Occurs when the access token is invalid, expired, or does not include the required scope. Re-authenticate to obtain a valid token. |
| AdminDeleteUser | UserNotFoundException | Occurs when the user to delete does not exist. This may be safely ignored during cleanup if the user was already deleted. |
| DeleteUserPoolClient | ResourceNotFoundException | Occurs when the app client to delete does not exist. This may be safely ignored during cleanup. |
| DeleteUserPool | ResourceNotFoundException | Occurs when the user pool to delete does not exist. This may be safely ignored during cleanup. |

## Metadata

| Action/Scenario | Metadata File | Metadata Key |
|----------------|---------------|--------------|
| Amazon Cognito User Pools Hello | cognito-identity-provider_metadata.yaml | cognito-identity-provider_Hello |
| Amazon Cognito User Pools ACR AMR Basics Scenario | cognito-identity-provider_metadata.yaml | cognito-identity-provider_Scenario_ACR_AMR |
| CreateUserPool | cognito-identity-provider_metadata.yaml | cognito-identity-provider_CreateUserPool |
| CreateUserPoolClient | cognito-identity-provider_metadata.yaml | cognito-identity-provider_CreateUserPoolClient |
| SignUp | cognito-identity-provider_metadata.yaml | cognito-identity-provider_SignUp |
| AdminConfirmSignUp | cognito-identity-provider_metadata.yaml | cognito-identity-provider_AdminConfirmSignUp |
| InitiateAuth | cognito-identity-provider_metadata.yaml | cognito-identity-provider_InitiateAuth |
| AssociateSoftwareToken | cognito-identity-provider_metadata.yaml | cognito-identity-provider_AssociateSoftwareToken |
| VerifySoftwareToken | cognito-identity-provider_metadata.yaml | cognito-identity-provider_VerifySoftwareToken |
| SetUserMFAPreference | cognito-identity-provider_metadata.yaml | cognito-identity-provider_SetUserMFAPreference |
| RespondToAuthChallenge | cognito-identity-provider_metadata.yaml | cognito-identity-provider_RespondToAuthChallenge |
| GetUser | cognito-identity-provider_metadata.yaml | cognito-identity-provider_GetUser |
| AdminDeleteUser | cognito-identity-provider_metadata.yaml | cognito-identity-provider_AdminDeleteUser |
| DeleteUserPoolClient | cognito-identity-provider_metadata.yaml | cognito-identity-provider_DeleteUserPoolClient |
| DeleteUserPool | cognito-identity-provider_metadata.yaml | cognito-identity-provider_DeleteUserPool |
