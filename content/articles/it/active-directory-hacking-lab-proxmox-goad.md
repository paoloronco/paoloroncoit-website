---
title: "Building an Active Directory Hacking Lab with Proxmox and GOAD"
description: "Un laboratorio Active Directory self-hosted con GOAD, Proxmox, Terraform e Ansible: dal deployment automatizzato all'analisi delle superfici di attacco."
pubDate: 2026-12-18
tags: ["security", "Active Directory", "penetration testing", "HomeLab", "Proxmox", "Infrastructure as Code"]
draft: false
category: security
---

Active Directory rappresenta uno dei componenti centrali delle infrastrutture IT aziendali e, allo stesso tempo, una delle superfici di attacco più interessanti dal punto di vista della cybersecurity.

Per approfondire le dinamiche di sicurezza degli ambienti Windows enterprise, ho realizzato un laboratorio Active Directory intenzionalmente vulnerabile all'interno del mio HomeLab, utilizzando Proxmox VE e GOAD (Game of Active Directory).

L'obiettivo era costruire un ambiente simile a quelli disponibili su piattaforme come Hack The Box, ma completamente self-hosted, personalizzabile e integrato nella mia infrastruttura.

## Building the Lab

Per il progetto ho utilizzato GOAD-Light, una versione del laboratorio open source sviluppato da Orange Cyberdefense, progettata per riprodurre configurazioni vulnerabili tipiche degli ambienti Active Directory.

- **DC01 — Kingslanding:** Domain Controller del root domain.
- **DC02 — Winterfell:** Domain Controller del child domain.
- **SRV02 — Castelblack:** member server con IIS, SMB e Microsoft SQL Server.
- **GOAD Manager:** container Linux dedicato al provisioning.
- **Kali Linux:** postazione per le attività di penetration testing.

L'ambiente utilizzava una VLAN dedicata e una forest Active Directory composta da due domini, consentendo di studiare anche scenari di compromissione che coinvolgono più domini e relazioni di trust.

## Infrastructure as Code

Anziché installare e configurare manualmente ogni server, ho utilizzato una combinazione di strumenti Infrastructure as Code e Configuration Management.

| Tecnologia | Funzione |
| --- | --- |
| Proxmox VE | Virtualizzazione dell'infrastruttura |
| Packer e MoxPack | Creazione automatizzata del template Windows Server 2019 |
| Terraform | Provisioning delle macchine virtuali |
| Ansible | Configurazione di Active Directory e dei servizi |
| UniFi | Segmentazione della rete |
| Python | Orchestrazione e integrazione con le API |

Ho inoltre configurato un'identità dedicata su Proxmox, utilizzando API token, Resource Pool, sei ruoli RBAC personalizzati e ACL per circoscrivere le autorizzazioni necessarie al provisioning.

Il deployment ha richiesto diverse attività di troubleshooting, principalmente legate alle dipendenze Python, alla configurazione WinRM, alla compatibilità dei plugin Packer e alle autorizzazioni delle API Proxmox.

| Operazione | Risultato |
| --- | --- |
| Creazione template Windows Server | 14 minuti e 38 secondi |
| Provisioning GOAD-Light | 1 ora, 2 minuti e 36 secondi |
| Windows Server distribuiti | 3 |
| Domini Active Directory | 2 |
| Errori Ansible nel deployment finale | 0 |

## Inside Active Directory

Prima di analizzare l'ambiente dal punto di vista offensivo, ho approfondito la configurazione dei servizi e i meccanismi che caratterizzano un'infrastruttura Windows enterprise.

Attraverso RDP, PowerShell e Windows Admin Center ho esplorato la struttura dei domini, i servizi di autenticazione, la gestione delle identità, le condivisioni di rete e i componenti della PKI interna.

Comprendere come vengono amministrati questi sistemi è fondamentale anche dal punto di vista offensivo: molte tecniche di attacco ad Active Directory derivano dall'abuso di funzionalità legittime, autorizzazioni e relazioni di fiducia, piuttosto che da vulnerabilità software tradizionali.

## Active Directory Penetration Testing

L'approccio adottato è stato quello delle fasi iniziali di un internal penetration test, partendo dalla discovery dell'infrastruttura e procedendo verso l'identificazione delle configurazioni potenzialmente vulnerabili e dei possibili attack path.

### Reconnaissance and Service Enumeration

Utilizzando Kali Linux e Nmap, ho ricostruito la superficie di attacco del laboratorio, identificando i servizi esposti dai Domain Controller e dal member server: Kerberos, LDAP e Global Catalog, SMB e RPC, WinRM e Remote Desktop, IIS, Microsoft SQL Server e servizi legati ad Active Directory Certificate Services.

La discovery ha permesso di comprendere il ruolo dei singoli sistemi e identificare le superfici da approfondire nelle successive fasi di assessment.

### SMB and NTLM Security

L'enumerazione SMB ha evidenziato una differenza significativa tra i Domain Controller e il member server. Mentre i Domain Controller richiedevano obbligatoriamente SMB Signing, il member server non lo richiedeva.

Questa configurazione rappresenta una delle condizioni rilevanti negli scenari di NTLM Relay, senza dimostrare da sola la possibilità di sfruttamento.

L'analisi delle condivisioni ha inoltre evidenziato risorse con descrizioni che indicavano autorizzazioni estese di lettura e scrittura. I permessi effettivi restano da verificare.

### Identity Enumeration and Kerberos

Attraverso LDAP è stato possibile ricostruire la struttura della forest, identificare i domini e analizzare le informazioni esposte dai servizi di directory.

In un ambiente Active Directory vulnerabile, questa fase rappresenta il punto di partenza per individuare account, service principal, gruppi privilegiati e relazioni tra identità.

Tra gli scenari offensivi approfondibili attraverso GOAD rientrano:

- **AS-REP Roasting:** abuso degli account configurati senza Kerberos pre-authentication.
- **Kerberoasting:** analisi della sicurezza dei service account associati a SPN.
- **Password Spraying:** valutazione della robustezza delle credenziali e delle policy di autenticazione.
- **Pass-the-Hash:** abuso dei meccanismi di autenticazione NTLM.
- **ACL Abuse:** escalation attraverso autorizzazioni e deleghe eccessive.

Queste tecniche evidenziano come configurazioni apparentemente indipendenti possano contribuire alla costruzione di percorsi di compromissione più articolati.

### Active Directory Certificate Services

Un'altra superficie particolarmente interessante è rappresentata da AD CS, il servizio Microsoft dedicato alla gestione dei certificati digitali.

Durante l'analisi delle connessioni LDAPS ho identificato la Certification Authority interna utilizzata da entrambi i Domain Controller.

La presenza di una PKI integrata con Active Directory introduce ulteriori scenari di sicurezza, tra cui configurazioni errate dei Certificate Template, autorizzazioni di enrollment e abuso dei meccanismi di autenticazione basati su certificati.

In determinate condizioni, queste configurazioni possono contribuire a percorsi di privilege escalation e compromissione delle identità di dominio.

## Attack Paths and CTF Scenarios

Uno degli aspetti più interessanti di GOAD è la possibilità di studiare vulnerabilità e configurazioni errate non come elementi isolati, ma come componenti di una possibile catena di compromissione.

Un tipico scenario CTF in Active Directory può attraversare diverse fasi:

1. Initial reconnaissance.
2. Identity and service enumeration.
3. Initial access.
4. Credential abuse.
5. Privilege escalation.
6. Lateral movement.
7. Domain compromise.

Strumenti come BloodHound, Impacket, NetExec e Certipy permettono di approfondire queste fasi, analizzando le relazioni tra identità, sistemi, autorizzazioni e servizi.

Nel mio laboratorio, le attività di enumerazione hanno permesso di identificare concretamente diverse superfici di attacco e configurazioni rilevanti, costruendo una base per questi scenari offensivi. Le tecniche avanzate rappresentano possibili approfondimenti, non compromissioni dimostrate.

La compromissione completa del dominio non è stata utilizzata come criterio di successo del progetto: l'obiettivo era comprendere l'infrastruttura, le sue debolezze e i possibili percorsi di attacco.

## From Red Team to Blue Team

Il valore di un ambiente come GOAD non si limita al penetration testing.

La possibilità di generare attività offensive controllate rende il laboratorio interessante anche per la Detection Engineering e lo sviluppo di use case difensivi.

| Tecnica | Possibile telemetria |
| --- | --- |
| Password Spraying | Windows Event ID 4625, 4771 |
| Kerberoasting | Windows Event ID 4769 |
| AS-REP Roasting | Windows Event ID 4768 |
| SMB Access | Windows Event ID 5140, 5145 |
| Process Execution | Windows Event ID 4688 |
| AD Object Modification | Windows Event ID 5136 |
| Certificate Enrollment | Windows Event ID 4886, 4887 |

Questi eventi, se opportunamente raccolti e correlati attraverso un SIEM come Splunk, possono contribuire allo sviluppo di detection, dashboard e scenari Purple Team. La loro disponibilità dipende dalle audit policy; un singolo evento non dimostra un attacco.

L'integrazione tra offensive e defensive security rappresenta una delle possibili evoluzioni di questo tipo di laboratorio.

## Infrastructure Lifecycle

Al termine delle attività ho salvato i backup delle macchine virtuali e del template Windows Server, documentando le configurazioni e completando il rollback delle risorse dedicate.

L'ambiente rimane così archiviato per un eventuale ripristino futuro, senza mantenere permanentemente attiva un'infrastruttura intenzionalmente vulnerabile o consumare inutilmente risorse del mio HomeLab.

## Final Thoughts

Realizzare questo laboratorio mi ha permesso di combinare diverse aree della cybersecurity in un unico progetto: Infrastructure as Code, Identity Security, Active Directory Penetration Testing e gestione delle infrastrutture.

L'aspetto più interessante è stato osservare come configurazioni, protocolli e autorizzazioni interagiscano tra loro, contribuendo alla sicurezza complessiva di un ambiente enterprise.

GOAD rappresenta un'ottima opportunità per studiare queste dinamiche in maniera pratica, andando oltre la teoria e lavorando direttamente su un'infrastruttura Active Directory realistica.

La possibilità di costruire, analizzare, modificare e ripristinare autonomamente l'ambiente rende inoltre questo approccio particolarmente interessante per chi dispone di un HomeLab e vuole approfondire la sicurezza delle infrastrutture aziendali.

## References

- [GOAD — Game of Active Directory](https://github.com/Orange-Cyberdefense/GOAD)
- [Proxmox VE](https://www.proxmox.com/en/proxmox-virtual-environment/overview)
- [BloodHound](https://github.com/SpecterOps/BloodHound)
- [Impacket](https://github.com/fortra/impacket)
- [NetExec](https://github.com/Pennyw0rth/NetExec)
- [MITRE ATT&CK](https://attack.mitre.org/)
