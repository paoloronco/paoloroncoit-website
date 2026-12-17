---
title: "Quando una vulnerabilità diventa un'opportunità: il caso di OrbitPage"
description: "Dalla responsible disclosure all'assegnazione del CVE-2026-151806: un'esperienza concreta di cybersecurity, sviluppo assistito dall'intelligenza artificiale e sicurezza open source."
pubDate: 2026-09-15
updatedDate: 2026-12-17
tags: ["security", "OrbitPage", "open source", "2FA", "JWT", "CVE", "AI"]
draft: false
category: security
---

## Il contesto

OrbitPage è un progetto personale nato dalla volontà di realizzare una piattaforma per la creazione e la gestione di pagine personali, disponibile sia come servizio SaaS sia in versione open source self-hosted.

Non sono uno sviluppatore software di professione. Il mio background è nella cybersecurity e nella cloud security, mentre la realizzazione di OrbitPage è stata possibile anche grazie all'utilizzo dell'intelligenza artificiale come strumento di supporto allo sviluppo.

Occuparmi direttamente del prodotto, dalla sua architettura all'infrastruttura, mi ha permesso di confrontarmi con problematiche di sicurezza da una prospettiva diversa rispetto a quella della mia attività professionale.

Una di queste è stata la gestione di una vulnerabilità reale, oggi identificata ufficialmente come **CVE-2026-151806**.

## La scoperta della vulnerabilità

Nel settembre 2026, il security researcher Onurcan Genç ha individuato una vulnerabilità nel sistema di autenticazione a due fattori della versione open source di OrbitPage.

La segnalazione è avvenuta privatamente, attraverso un processo di responsible disclosure, consentendomi di analizzare il problema e intervenire prima della divulgazione pubblica.

I crediti per la scoperta appartengono interamente al researcher. Il mio ruolo è stato quello di maintainer del progetto, occupandomi della gestione della segnalazione, della correzione e della successiva documentazione pubblica.

## Il problema di sicurezza

La vulnerabilità riguardava la gestione dei token JWT durante il processo di autenticazione a due fattori (2FA).

In particolare, il sistema non distingueva in maniera sufficientemente rigorosa i token temporanei, utilizzati per completare il secondo fattore di autenticazione, dai token destinati alle sessioni autenticate.

In presenza di credenziali valide, questo comportamento consentiva di aggirare il secondo fattore di autenticazione.

| Campo | Dettaglio |
| --- | --- |
| CVE | CVE-2026-151806 |
| Vulnerabilità | Two-Factor Authentication Bypass |
| Severità | High |
| CVSS 3.1 | 8.1/10 |
| Versioni interessate | 4.8.0 – 4.21.0 |
| Versione corretta | 4.21.1 |
| Security researcher | Onurcan Genç |
| Stato | Risolta |

Il problema non risiedeva nella tecnologia JWT in sé, ma nel modo in cui veniva utilizzata all'interno dell'architettura di autenticazione.

## Dalla segnalazione alla correzione

La correzione, introdotta con OrbitPage 4.21.1, ha previsto una revisione dei meccanismi di generazione e validazione dei token, introducendo una separazione più rigorosa tra i diversi contesti di autenticazione.

Sono stati inoltre introdotti test di regressione dedicati, con l'obiettivo di evitare che future modifiche al codice possano reintrodurre la stessa vulnerabilità.

L'aspetto interessante di questa esperienza non è stato soltanto risolvere il problema, ma trasformare una segnalazione esterna in un miglioramento strutturale della sicurezza del prodotto.

## Dal Security Advisory al CVE ufficiale

Il 14 settembre 2026 è stato pubblicato il GitHub Security Advisory GHSA-gfh5-m7w7-f6g2, documentando pubblicamente la vulnerabilità e la relativa correzione.

Al momento della prima pubblicazione di questo articolo, la richiesta di assegnazione di un CVE era ancora in attesa.

La vulnerabilità ha successivamente ricevuto l'identificativo ufficiale **CVE-2026-151806**, entrando a far parte del catalogo internazionale delle vulnerabilità pubblicamente note.

Questo passaggio garantisce una maggiore tracciabilità del problema e permette a security researcher, amministratori e piattaforme di vulnerability management di fare riferimento a un identificativo univoco e riconosciuto a livello internazionale.

Per un progetto personale e indipendente come OrbitPage, rappresenta un'esperienza significativa di gestione del ciclo di vita di una vulnerabilità.

## Sviluppare con l'AI: opportunità e responsabilità

L'intelligenza artificiale ha contribuito in maniera significativa alla realizzazione di OrbitPage, permettendomi di trasformare idee e competenze tecniche in un prodotto concreto.

Tuttavia, utilizzare l'AI per sviluppare software non elimina la responsabilità di chi lo realizza, lo pubblica e lo mantiene.

La revisione del codice, la validazione delle scelte architetturali, il testing e la gestione delle vulnerabilità rimangono attività fondamentali, indipendentemente dagli strumenti utilizzati durante lo sviluppo.

Questa esperienza ha rafforzato la mia consapevolezza dell'importanza di integrare la sicurezza lungo tutto il ciclo di vita del software, soprattutto in un contesto in cui l'intelligenza artificiale rende lo sviluppo sempre più accessibile.

## Il valore della sicurezza open source

Uno degli aspetti che apprezzo maggiormente dell'open source è la possibilità di ricevere contributi anche da persone esterne al progetto.

In questo caso, il contributo di un security researcher ha permesso di individuare un problema, migliorare il prodotto e rendere più robusta la sua architettura di autenticazione.

L'esistenza di una vulnerabilità non è certamente un risultato da celebrare. Ritengo però importante valorizzare il modo in cui viene gestita: attraverso collaborazione, responsabilità e trasparenza.

Dal punto di vista personale, questa esperienza mi ha permesso di confrontarmi direttamente con un processo di vulnerability management, non soltanto come professionista della cybersecurity, ma come responsabile del prodotto interessato.

Un'esperienza che porterò con me anche nello sviluppo dei miei progetti futuri.

## Credits e riferimenti

Un ringraziamento a Onurcan Genç per aver individuato e segnalato responsabilmente la vulnerabilità, contribuendo al miglioramento della sicurezza di OrbitPage.

* [CVE-2026-151806 — CVE Program](https://www.cve.org/CVERecord?id=CVE-2026-151806)
* [GitHub Security Advisory — GHSA-gfh5-m7w7-f6g2](https://github.com/paoloronco/OrbitPage/security/advisories/GHSA-gfh5-m7w7-f6g2)
* [OrbitPage — GitHub Repository](https://github.com/paoloronco/OrbitPage)
* [OrbitPage — Security Policy](https://github.com/paoloronco/OrbitPage/security/policy)
* [OrbitPage — Sito ufficiale](https://orbitpage.com)
* [Analisi tecnica di Onurcan Genç](https://onurcangenc.com.tr/blog/two-factor-authentication-bypass-via-jwt-challenge-token-reuse)
