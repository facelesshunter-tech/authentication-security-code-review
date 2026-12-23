# Authentication Fundamentals — Source-Code Review

## 1. Overview

Authentication is the process of verifying the identity of an entity attempting to access an application or system.

In a typical web application, authentication involves receiving credentials, identifying the associated account, verifying the submitted credentials, and establishing an authenticated identity.

From an Application Security perspective, authentication must be reviewed as an end-to-end security process rather than simply checking whether a login endpoint exists.

A source-code reviewer must understand where authentication data originates, how it flows through the application, which security controls are enforced, and whether the implementation can be abused.

## 2. Authentication Workflow

A simplified password-based authentication workflow consists of:

1. Receiving authentication credentials.
2. Validating the request structure.
3. Locating the corresponding user account.
4. Retrieving the stored password hash.
5. Verifying the submitted password against the stored hash.
6. Enforcing additional authentication requirements, where applicable.
7. Establishing an authenticated session or issuing an access token.
8. Recording relevant authentication events.

### Expected security behavior

- Credentials must be transmitted over a secure channel.
- Passwords must never be stored in plaintext.
- Password verification must use an appropriate password-hashing library.
- Authentication failures must not unnecessarily disclose account information.
- Automated credential guessing must be appropriately restricted.
- Sessions and tokens must be generated and managed securely.
- Authentication decisions must be enforced server-side.

## 3. Authentication Source-Code Review

A professional source-code review begins by identifying the authentication entry point and tracing the execution path.

Consider the following simplified FastAPI implementation.

### 3.1 Vulnerable implementation

**File:** `examples/vulnerable_login.py`

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class LoginRequest(BaseModel):
    email: str
    password: str


users = {
    "alice@example.com": {
        "password": "MyPassword123"
    }
}


@app.post("/login")
async def login(data: LoginRequest):

    user = users.get(data.email)

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user["password"] != data.password:
        raise HTTPException(
            status_code=401,
            detail="Incorrect password"
        )

    return {
        "message": "Login successful"
    }
```

This implementation contains multiple security weaknesses. The dictionary is used only as a simplified stand-in for persistent user storage.

### 3.2 Identify the entry point

```python
@app.post("/login")
async def login(data: LoginRequest):
```

This function is the authentication entry point.

The endpoint accepts an HTTP POST request containing authentication credentials.

The reviewer should identify:

- The HTTP method and route.
- The request schema.
- The source of the submitted credentials.
- The functions and dependencies involved in authentication.

### 3.3 Trace user-controlled input

```python
user = users.get(data.email)
```

The email originates from the HTTP request body.

FastAPI parses the request and uses the Pydantic model to expose the supplied email through `data.email`.

The input then flows into the account lookup operation.

**Security observation:** Client-supplied data is untrusted, even when it has passed schema validation.

Pydantic validation does not establish account ownership or authenticate the person submitting the email.

### 3.4 Identify plaintext password storage

```python
if user["password"] != data.password:
```

The implementation directly compares the submitted password with a plaintext password stored in the user record.

**Root cause:** Passwords are stored and verified as plaintext rather than using an appropriate password-hashing mechanism.

**Security impact:**

- A database disclosure exposes users' actual passwords.
- Compromised backups may reveal credentials.
- Attackers may reuse exposed passwords against other services.
- Internal personnel with database access may see users' passwords.

### 3.5 Identify account enumeration

```python
if not user:
    raise HTTPException(
        status_code=404,
        detail="User not found"
    )
```

The application returns a different response when an account does not exist.

Compare this with:

```python
if user["password"] != data.password:
    raise HTTPException(
        status_code=401,
        detail="Incorrect password"
    )
```

**Root cause:** Authentication failures produce distinguishable responses based on account existence.

**Security impact:** An attacker may identify registered accounts by observing response messages, status codes, timing, or other observable differences.

Rate limiting can reduce automated enumeration but does not eliminate the underlying information disclosure.

## 4. Secure Implementation Principles

### 4.1 Password hashing

Passwords should be stored using a password-hashing algorithm designed to resist offline guessing attacks.

Argon2id is an appropriate modern choice.

The application should:

- Hash passwords during registration.
- Store the resulting hash rather than the original password.
- Verify passwords using the password-hashing library.
- Use appropriate hashing parameters.
- Support safe password-hash upgrades when needed.

### 4.2 Generic authentication failures

The application should avoid revealing whether an account exists.

A generic failure response can be used:

```python
raise HTTPException(
    status_code=401,
    detail="Invalid email or password"
)
```

A generic message alone is insufficient if other observable behavior still reveals account existence.

The reviewer should examine response status codes, timing, response bodies, and other differences.

### 4.3 Abuse prevention

Authentication endpoints should implement appropriate protections against automated attacks.

Review areas include:

- Rate limiting.
- Password guessing protection.
- Credential stuffing detection.
- Monitoring and security logging.
- Appropriate account recovery controls.

Account lockout should be designed carefully to avoid creating an easy denial-of-service mechanism against legitimate users.

## 5. Secure Password Verification Example

**File:** `examples/secure_login.py`

```python
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def verify_login(submitted_password: str, stored_hash: str) -> bool:
    return password_hash.verify(
        submitted_password,
        stored_hash
    )
```

This example demonstrates password verification only. It is not a complete production login endpoint.

In a complete application, account lookup, generic failure handling, abuse prevention, account status checks, and secure session or token issuance must also be implemented.

The password hash should be generated during registration:

```python
stored_hash = password_hash.hash("MyPassword123")
```

The verification function handles the salt and password-hashing process. The application should not manually compare newly generated hash strings.

## 6. Source-Code Review Findings

| Finding | Root cause | Security impact |
|---|---|---|
| Plaintext password storage | Password stored without password hashing | Credential disclosure |
| Account enumeration | Different responses for different authentication failures | Disclosure of registered accounts |

These are findings in the deliberately vulnerable educational example, not findings from an assessment of a real production system.

## 7. Authentication Review Checklist

### Input and request handling

- [ ] Identify the authentication endpoint.
- [ ] Identify all credential inputs.
- [ ] Trace user-controlled input through the authentication flow.
- [ ] Review request validation.
- [ ] Determine whether sensitive credentials are protected in transit.

### Password handling

- [ ] Verify that passwords are never stored in plaintext.
- [ ] Identify the password-hashing algorithm.
- [ ] Review password-hashing parameters.
- [ ] Verify the password verification implementation.
- [ ] Check for unsafe password logging.

### Authentication failure handling

- [ ] Check for account enumeration.
- [ ] Compare failure messages and HTTP status codes.
- [ ] Investigate response timing differences.
- [ ] Review rate limiting and abuse prevention.
- [ ] Check whether failed attempts are appropriately monitored.

### Authentication completion

- [ ] Identify how successful authentication establishes identity.
- [ ] Review session or token creation.
- [ ] Check that authentication state is established securely.
- [ ] Review session and token lifecycle controls.

## 8. Review Methodology

The investigation follows this sequence:

1. Identify the authentication entry point.
2. Trace credential input.
3. Locate account lookup logic.
4. Examine password storage and verification.
5. Review authentication failure behavior.
6. Identify missing or incorrectly implemented security controls.
7. Determine the root cause and potential impact.
8. Implement an appropriate secure solution.
9. Validate the implementation with security tests.

## 9. References

- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [FastAPI Security Documentation](https://fastapi.tiangolo.com/tutorial/security/)
- [Pydantic Documentation](https://docs.pydantic.dev/latest/)

---

**Project:** Authentication Security Code Review
**Section:** 00 — Authentication Foundations
**Lesson:** 1.1 — Authentication Fundamentals
**Status:** Documented; practical validation pending
