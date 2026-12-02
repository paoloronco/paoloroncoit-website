---
title: "n8n Templates"
summary: "Collection of free and paid n8n workflows for automation, API integrations, AI, document processing, notifications, and cloud operations, including importable templates and dedicated documentation."
category: "automation"
stack: ["n8n", "JSON", "JavaScript", "HTML"]
problem: "Building every automation from scratch slows experimentation and makes proven configurations harder to reuse."
solution: "The repository organizes exportable workflows, setup guides, assets, and examples into independent, modular use cases."
outcome: "A browsable catalog of n8n templates that can be imported, studied, and adapted to different integrations."
featured: true
order: 1
draft: false
links:
  - label: "GitHub repository"
    href: "https://github.com/paoloronco/n8n-templates"
  - label: "Online catalog"
    href: "https://paoloronco.github.io/n8n-templates/"
---

## Reusable automations

The project collects workflows for tasks such as invoice archiving, news aggregation, certificate creation and validation, and notification systems. Each template keeps its JSON file, instructions, and setup material together.

## Approach

The folder structure makes every automation self-contained: a workflow can be imported into n8n and then connected to the credentials and services available in its target environment.

## OrbitPage automations

The collection includes workflows for updating menus and videos, preparing campaign pages and reviewing [OrbitPage](https://orbitpage.com/en-US) analytics. To connect the managed service to n8n, the [API token and automation guide](https://orbitpage.com/en-US/docs/api-tokens) explains how to create a token with the required permissions. Importable files and per-workflow instructions are in the [OrbitPage collection](https://github.com/paoloronco/n8n-templates/tree/main/workflows/orbitpage).
