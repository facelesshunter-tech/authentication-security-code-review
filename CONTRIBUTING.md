# Contributing Guidelines

## Purpose

This repository documents practical authentication security research, source-code review, vulnerability analysis, secure coding, and security testing.

Every contribution should demonstrate technical understanding and reproducible evidence.

## Investigation Standards

Each vulnerability investigation should follow this structure:

1. **Security concept:** Explain the relevant security mechanism and expected behavior.
2. **Code location:** Identify the relevant functions, classes, routes, middleware, or dependencies.
3. **Code analysis:** Explain how the implementation works and trace relevant data flows.
4. **Root cause:** Identify the precise implementation mistake or missing security control.
5. **Security impact:** Explain what an attacker could achieve and under what conditions.
6. **Demonstration:** Provide a controlled, reproducible test scenario.
7. **Remediation:** Implement an appropriate secure alternative.
8. **Validation:** Include tests that demonstrate the original weakness and verify the fix.

## Code Quality

All code examples must:

- Be readable and appropriately structured.
- Use meaningful variable and function names.
- Follow relevant language conventions.
- Avoid hardcoded secrets and credentials.
- Include appropriate error handling.
- Demonstrate security controls explicitly.
- Avoid presenting incomplete snippets as production-ready solutions.

## Testing Requirements

Where applicable, include:

- Tests for expected successful behavior.
- Tests for invalid or malicious input.
- Tests for authentication failures.
- Tests for relevant security boundaries.
- Regression tests confirming that the vulnerability is fixed.

## Documentation Requirements

Every investigation should explain not only what is wrong, but why it is wrong.

Claims about vulnerabilities must be supported by source-code evidence, reproducible behavior, or authoritative technical references.

## Responsible Security Research

- Test only systems you own or are explicitly authorized to assess.
- Use synthetic data in demonstrations.
- Never publish confidential source code, credentials, personal data, or private security findings.
- Do not include real company vulnerabilities without explicit approval.

## Contribution Quality

A contribution should be technically accurate, reproducible, clearly explained, and relevant to authentication security.

The goal is not to accumulate vulnerability names. The goal is to demonstrate the ability to review code, recognize security weaknesses, write secure implementations, and verify the results.