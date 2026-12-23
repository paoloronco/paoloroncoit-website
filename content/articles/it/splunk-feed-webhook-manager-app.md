---
title: "Automatizzare feed e webhook in Splunk: la mia app su Splunkbase"
description: "Un'applicazione per semplificare la gestione delle lookup, l'acquisizione di feed esterni e l'integrazione con altre piattaforme."
pubDate: 2026-12-23
tags: ["Splunk", "SIEM", "cybersecurity", "automation", "development"]
draft: false
category: security
---

Mantenere aggiornate le lookup e integrare Splunk con servizi esterni sono attività che possono richiedere script dedicati, configurazioni manuali e manutenzione nel tempo.

Per semplificare queste operazioni ho sviluppato **Feed and Webhook Manager App**, un'applicazione per Splunk Enterprise, disponibile pubblicamente su Splunkbase.

L'applicazione riunisce in un'unica interfaccia due funzionalità indipendenti: la gestione automatizzata dei feed esterni e l'invio dei risultati degli alert verso servizi di terze parti.

## Feed Manager

Il Feed Manager permette di acquisire dati da sorgenti HTTPS esterne e utilizzarli per aggiornare automaticamente le lookup CSV di Splunk.

Le principali funzionalità includono:

- Configurazione di sorgenti dati esterne.
- Aggiornamento automatico e schedulato delle lookup.
- Anteprima e validazione dei dati CSV.
- Conservazione dell'ultima lookup valida in caso di errori.

I possibili utilizzi spaziano dalla gestione di indicatori di compromissione (IoC) all'aggiornamento di inventari, liste personalizzate e informazioni di contesto utilizzate nelle ricerche e nelle regole di detection.

### La differenza rispetto a Splunk Enterprise Security

Splunk Enterprise Security (ES) dispone già di un sistema nativo per la gestione della Threat Intelligence, precedentemente conosciuto come Threat Intelligence Framework (TIF).

Questo sistema acquisisce ed elabora feed di Threat Intelligence, normalizzando gli indicatori di compromissione all'interno di specifiche collezioni KV Store, come `ip_intel`, `file_intel` e `http_intel`. Gli indicatori vengono successivamente utilizzati dalle Threat Matching Searches per effettuare correlazioni con gli eventi attraverso i Data Model di Splunk ES.

Il Feed Manager adotta un approccio differente: anziché normalizzare i dati secondo uno schema predefinito di Threat Intelligence, acquisisce e aggiorna direttamente lookup CSV personalizzate, lasciando all'utente il controllo sulla struttura dei dati e sulle logiche di correlazione implementate tramite SPL.

Questo permette di gestire non soltanto indicatori di compromissione, ma anche allowlist, blocklist, inventari, mapping applicativi e dataset specifici per singoli use case.

L'obiettivo non è quindi sostituire le funzionalità native di Enterprise Security, ma offrire un meccanismo indipendente per automatizzare la gestione delle lookup, senza introdurre dipendenze dal framework di Threat Intelligence di ES.

L'applicazione può essere utilizzata direttamente su Splunk Enterprise, come nel mio homelab, dove utilizzo una Developer License gratuita senza Enterprise Security.

## Webhook Manager

Il Webhook Manager nasce dall'esigenza di rendere più flessibile l'integrazione tra Splunk e piattaforme esterne.

Permette di configurare webhook personalizzati, selezionare i campi dei risultati da trasmettere, gestire l'autenticazione e verificare la risposta JSON del servizio destinatario.

Un possibile caso d'uso è l'integrazione con n8n, piattaforma che utilizzo per diverse automazioni del mio homelab, attraverso la quale è possibile gestire notifiche, arricchire gli alert o avviare ulteriori workflow.

Lo stesso approccio può essere applicato a sistemi di ticketing, piattaforme SOAR e API personalizzate.

## Sicurezza e affidabilità

La gestione delle credenziali e degli errori è parte integrante dell'applicazione.

Password e bearer token vengono gestiti attraverso Splunk Credential Storage, utilizzando i meccanismi nativi della piattaforma.

La validazione dei feed prima dell'aggiornamento e la conservazione dell'ultima lookup valida riducono il rischio che un errore nella sorgente esterna comprometta le ricerche che ne fanno uso.

Per i webhook, la selezione dei campi da trasmettere permette invece di controllare quali informazioni vengono condivise con i sistemi destinatari.

## Pubblicazione su Splunkbase

Con la pubblicazione su Splunkbase ho scelto di rendere disponibile l'applicazione anche alla community Splunk.

Il progetto si aggiunge alle integrazioni e alle automazioni che ho sviluppato negli ambiti della cybersecurity e della gestione delle infrastrutture, con l'obiettivo di semplificare attività operative attraverso strumenti personalizzabili.

**Feed and Webhook Manager App**

- Versione: 1.15.13
- Compatibilità: Splunk Enterprise 9.4, 10.4 e 10.6
- Categorie: IT Operations, Utilities
- Sviluppatore: Paolo Ronco

[Visualizza l'applicazione su Splunkbase](https://splunkbase.splunk.com/app/10970)
