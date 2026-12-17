---
title: "When a vulnerability becomes an opportunity: the OrbitPage case"
description: "From responsible disclosure to the assignment of CVE-2026-151806: a real-world experience in cybersecurity, AI-assisted development, and open-source security."
pubDate: 2026-09-15
updatedDate: 2026-12-17
tags: ["security", "OrbitPage", "open source", "2FA", "JWT", "CVE", "AI"]
draft: false
category: security
---

## The context

OrbitPage is a personal project born out of a desire to build a platform for creating and managing personal pages, available both as a SaaS service and as an open-source, self-hosted edition.

I am not a software developer by profession. My background is in cybersecurity and cloud security, and building OrbitPage was made possible in part by using artificial intelligence to support the development process.

Being directly responsible for the product, from its architecture to its infrastructure, has allowed me to approach security challenges from a different perspective than in my professional work.

One of these challenges was handling a real vulnerability, now officially identified as **CVE-2026-151806**.

## Discovering the vulnerability

In September 2026, security researcher Onurcan Genç identified a vulnerability in the two-factor authentication system of the open-source edition of OrbitPage.

The issue was reported privately through a responsible disclosure process, allowing me to analyze and address it before public disclosure.

Full credit for the discovery belongs to the researcher. My role was that of the project maintainer, handling the report, remediation, and subsequent public documentation.

## The security issue

The vulnerability concerned the handling of JWTs during the two-factor authentication (2FA) process.

Specifically, the system did not enforce a sufficiently strict distinction between temporary tokens used to complete the second authentication factor and tokens intended for authenticated sessions.

With valid credentials, this behavior allowed the second authentication factor to be bypassed.

| Field | Details |
| --- | --- |
| CVE | CVE-2026-151806 |
| Vulnerability | Two-Factor Authentication Bypass |
| Severity | High |
| CVSS 3.1 | 8.1/10 |
| Affected versions | 4.8.0 – 4.21.0 |
| Fixed version | 4.21.1 |
| Security researcher | Onurcan Genç |
| Status | Remediated |

The issue was not inherent to JWT technology itself, but rather to how it was used within the authentication architecture.

## From disclosure to remediation

The fix, introduced in OrbitPage 4.21.1, involved revising the token generation and validation mechanisms to enforce stricter separation between authentication contexts.

Dedicated regression tests were also introduced to help prevent future code changes from reintroducing the same vulnerability.

What made this experience particularly interesting was not simply fixing the issue, but turning an external report into a structural improvement to the product's security.

## From a Security Advisory to an official CVE

On September 14, 2026, GitHub Security Advisory GHSA-gfh5-m7w7-f6g2 was published, publicly documenting the vulnerability and its remediation.

When this article was first published, the request for a CVE identifier was still pending.

The vulnerability has since received the official identifier **CVE-2026-151806**, becoming part of the international catalog of publicly known vulnerabilities.

This provides greater traceability and allows security researchers, administrators, and vulnerability management platforms to refer to the issue using a unique, internationally recognized identifier.

For a personal, independent project like OrbitPage, this represents a meaningful experience in managing the vulnerability lifecycle.

## Building with AI: opportunities and responsibilities

Artificial intelligence has contributed significantly to the creation of OrbitPage, allowing me to turn ideas and technical skills into a tangible product.

However, using AI to build software does not remove the responsibility of those who create, publish, and maintain it.

Code review, validation of architectural decisions, testing, and vulnerability management remain essential, regardless of the tools used during development.

This experience has reinforced my awareness of the importance of integrating security throughout the software lifecycle, especially as artificial intelligence makes software development increasingly accessible.

## The value of open-source security

One of the aspects I appreciate most about open source is the opportunity to receive contributions from people outside the project.

In this case, a security researcher's contribution helped identify an issue, improve the product, and strengthen its authentication architecture.

The existence of a vulnerability is certainly not something to celebrate. What I believe deserves recognition is how it is handled: through collaboration, responsibility, and transparency.

On a personal level, this experience allowed me to engage directly with a vulnerability management process, not only as a cybersecurity professional but also as the person responsible for the affected product.

It is an experience I will carry forward into my future projects.

## Credits and references

Thank you to Onurcan Genç for discovering and responsibly reporting the vulnerability, contributing to the improvement of OrbitPage's security.

* [CVE-2026-151806 — CVE Program](https://www.cve.org/CVERecord?id=CVE-2026-151806)
* [GitHub Security Advisory — GHSA-gfh5-m7w7-f6g2](https://github.com/paoloronco/OrbitPage/security/advisories/GHSA-gfh5-m7w7-f6g2)
* [OrbitPage — GitHub Repository](https://github.com/paoloronco/OrbitPage)
* [OrbitPage — Security Policy](https://github.com/paoloronco/OrbitPage/security/policy)
* [OrbitPage — Official Website](https://orbitpage.com)
* [Onurcan Genç's technical analysis](https://onurcangenc.com.tr/blog/two-factor-authentication-bypass-via-jwt-challenge-token-reuse)
