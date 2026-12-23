---
title: "Automating feeds and webhooks in Splunk: my app on Splunkbase"
description: "An application designed to simplify lookup management, external feed ingestion, and integration with other platforms."
pubDate: 2026-12-23
tags: ["Splunk", "SIEM", "cybersecurity", "automation", "development"]
draft: false
category: security
---

Keeping lookups up to date and integrating Splunk with external services can require dedicated scripts, manual configuration, and ongoing maintenance.

To simplify these tasks, I developed **Feed and Webhook Manager App**, an application for Splunk Enterprise that is publicly available on Splunkbase.

The application brings two independent features together in a single interface: automated external feed management and the delivery of alert results to third-party services.

## Feed Manager

Feed Manager retrieves data from external HTTPS sources and uses it to automatically update Splunk CSV lookups.

Its main features include:

- Configuration of external data sources.
- Automated, scheduled lookup updates.
- CSV data preview and validation.
- Retention of the last valid lookup if an error occurs.

Potential use cases range from managing indicators of compromise (IoCs) to updating inventories, custom lists, and contextual information used in searches and detection rules.

### How it differs from Splunk Enterprise Security

Splunk Enterprise Security (ES) already provides native threat intelligence capabilities, formerly known as the Threat Intelligence Framework (TIF).

This system ingests and processes threat intelligence feeds, normalizing indicators of compromise into dedicated KV Store collections such as `ip_intel`, `file_intel`, and `http_intel`. Threat matching searches then use these indicators to correlate events through Splunk ES data models.

Feed Manager takes a different approach. Rather than normalizing data according to a predefined threat intelligence schema, it retrieves and updates custom CSV lookups directly, giving users control over the data structure and correlation logic implemented in SPL.

This makes it possible to manage not only indicators of compromise, but also allowlists, blocklists, inventories, application mappings, and datasets tailored to individual use cases.

The goal is not to replace the native capabilities of Enterprise Security, but to provide an independent mechanism for automating lookup management without introducing dependencies on the ES threat intelligence framework.

The application runs directly on Splunk Enterprise, as in my homelab, where I use a free Developer License without Enterprise Security.

## Webhook Manager

Webhook Manager addresses the need for more flexible integration between Splunk and external platforms.

It allows users to configure custom webhooks, select which result fields to send, manage authentication, and inspect the JSON response from the receiving service.

One possible use case is integration with n8n, a platform I use for several homelab automations. It can handle notifications, enrich alerts, or trigger additional workflows.

The same approach can be applied to ticketing systems, SOAR platforms, and custom APIs.

## Security and reliability

Credential and error handling are integral parts of the application.

Passwords and bearer tokens are managed through Splunk Credential Storage, using the platform's native mechanisms.

Validating feeds before updating lookups and retaining the last valid lookup reduce the risk of an error in an external source disrupting searches that depend on it.

For webhooks, selecting the fields to transmit gives users control over which information is shared with receiving systems.

## Publishing on Splunkbase

By publishing the application on Splunkbase, I chose to make it available to the wider Splunk community.

The project joins the integrations and automations I have developed in cybersecurity and infrastructure management, with the aim of simplifying operational tasks through customizable tools.

**Feed and Webhook Manager App**

- Version: 1.15.13
- Compatibility: Splunk Enterprise 9.4, 10.4, and 10.6
- Categories: IT Operations, Utilities
- Developer: Paolo Ronco

[View the application on Splunkbase](https://splunkbase.splunk.com/app/10970)
