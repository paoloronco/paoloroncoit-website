---
title: "n8n Templates"
summary: "I workflow n8n che utilizzo nei miei progetti e nel mio homelab, raccolti con file importabili, istruzioni e materiali per configurarli."
category: "automation"
stack: ["n8n", "JSON", "JavaScript", "HTML"]
problem: "Costruire ogni automazione da zero rallenta la sperimentazione e rende più difficile riutilizzare configurazioni già collaudate."
solution: "La repository organizza workflow esportabili, guide di configurazione, asset ed esempi per casi d'uso indipendenti e modulari."
outcome: "Un catalogo consultabile di template n8n che possono essere importati, studiati e adattati alle proprie integrazioni."
featured: true
order: 1
draft: false
links:
  - label: "Repository GitHub"
    href: "https://github.com/paoloronco/n8n-templates"
  - label: "Catalogo online"
    href: "https://paoloronco.github.io/n8n-templates/"
---

## Automazioni riutilizzabili

Il progetto raccoglie workflow per attività come archiviazione di fatture, aggregazione di notizie, creazione e verifica di certificati e sistemi di notifica. Ogni template mantiene vicini file JSON, istruzioni e materiali necessari alla configurazione.

## Approccio

La struttura per cartelle rende ogni automazione un'unità indipendente: il workflow può essere importato in n8n e poi collegato alle credenziali e ai servizi del proprio ambiente.

## Automazioni per OrbitPage

La raccolta include workflow per aggiornare menu e video, preparare pagine di campagna e rivedere le analytics di [OrbitPage](https://orbitpage.com/it-IT). Per collegare il servizio gestito a n8n, la [guida ai token API e alle automazioni](https://orbitpage.com/it-IT/docs/api-tokens) spiega come creare un token con i permessi necessari. I file importabili e le istruzioni di ogni workflow sono nella [raccolta OrbitPage](https://github.com/paoloronco/n8n-templates/tree/main/workflows/orbitpage).
