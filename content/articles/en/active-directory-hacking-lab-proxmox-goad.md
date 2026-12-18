---
title: "Building an Active Directory Hacking Lab with Proxmox and GOAD"
description: "Building a self-hosted Active Directory hacking lab with GOAD and Proxmox, exploring automated infrastructure deployment, identity security and enterprise attack paths."
pubDate: 2026-12-18
tags: ["security", "Active Directory", "penetration testing", "HomeLab", "Proxmox", "Infrastructure as Code"]
draft: false
category: security
---

Active Directory is a central component of enterprise IT infrastructure and one of the most interesting attack surfaces from a cybersecurity perspective.

To explore the security of enterprise Windows environments, I built an intentionally vulnerable Active Directory lab in my HomeLab using Proxmox VE and GOAD (Game of Active Directory).

The goal was to create an environment similar to those available on platforms such as Hack The Box, but entirely self-hosted, customizable and integrated into my own infrastructure.

## Building the Lab

For this project, I used GOAD-Light, a version of the open-source lab developed by Orange Cyberdefense, designed to reproduce vulnerable configurations commonly associated with Active Directory environments.

- **DC01 — Kingslanding:** root domain controller.
- **DC02 — Winterfell:** child domain controller.
- **SRV02 — Castelblack:** member server running IIS, SMB and Microsoft SQL Server.
- **GOAD Manager:** Linux container dedicated to provisioning.
- **Kali Linux:** workstation for penetration testing activities.

The environment used a dedicated VLAN and an Active Directory forest containing two domains, providing a setting for studying compromise scenarios involving multiple domains and trust relationships.

## Infrastructure as Code

Rather than installing and configuring each server manually, I used a combination of Infrastructure as Code and configuration management tools.

| Technology | Purpose |
| --- | --- |
| Proxmox VE | Infrastructure virtualization |
| Packer and MoxPack | Automated Windows Server 2019 template creation |
| Terraform | Virtual machine provisioning |
| Ansible | Active Directory and service configuration |
| UniFi | Network segmentation |
| Python | Orchestration and API integration |

I also configured a dedicated Proxmox identity, using an API token, resource pools, six custom RBAC roles and ACLs to scope the permissions required for provisioning.

Deployment involved troubleshooting Python dependencies, WinRM configuration, Packer plugin compatibility and Proxmox API permissions.

| Operation | Result |
| --- | --- |
| Windows Server template creation | 14 minutes and 38 seconds |
| GOAD-Light provisioning | 1 hour, 2 minutes and 36 seconds |
| Windows servers deployed | 3 |
| Active Directory domains | 2 |
| Ansible errors in the final deployment | 0 |

## Inside Active Directory

Before examining the environment from an offensive perspective, I explored the service configurations and mechanisms that characterize enterprise Windows infrastructure.

Using RDP, PowerShell and Windows Admin Center, I examined the domain structure, authentication services, identity management, network shares and internal PKI components.

Understanding how these systems are administered is also important from an offensive perspective. Many Active Directory attack techniques involve abusing legitimate features, permissions and trust relationships rather than traditional software vulnerabilities.

## Active Directory Penetration Testing

My approach followed the initial stages of an internal penetration test, starting with infrastructure discovery and moving toward identifying potentially vulnerable configurations and possible attack paths.

### Reconnaissance and Service Enumeration

Using Kali Linux and Nmap, I mapped the lab's attack surface, identifying services exposed by the domain controllers and member server: Kerberos, LDAP and Global Catalog, SMB and RPC, WinRM and Remote Desktop, IIS, Microsoft SQL Server and services associated with Active Directory Certificate Services.

Discovery helped establish the role of each system and identify surfaces for further assessment.

### SMB and NTLM Security

SMB enumeration revealed a significant difference between the domain controllers and the member server. While the domain controllers required SMB signing, the member server did not.

This configuration is one of the relevant conditions in NTLM relay scenarios, although it does not by itself demonstrate exploitability.

Share enumeration also identified resources whose descriptions suggested broad read and write permissions. Effective permissions remain to be verified.

### Identity Enumeration and Kerberos

LDAP queries helped reconstruct the forest structure, identify the domains and examine information exposed by directory services.

In a vulnerable Active Directory environment, this stage provides a starting point for identifying accounts, service principals, privileged groups and relationships between identities.

Offensive scenarios that can be explored through GOAD include:

- **AS-REP Roasting:** abuse of accounts configured without Kerberos pre-authentication.
- **Kerberoasting:** examining the security of service accounts associated with SPNs.
- **Password Spraying:** assessing credential strength and authentication policies.
- **Pass-the-Hash:** abuse of NTLM authentication mechanisms.
- **ACL Abuse:** privilege escalation through excessive permissions and delegation.

These techniques illustrate how seemingly independent configurations can contribute to more complex compromise paths.

### Active Directory Certificate Services

Another interesting surface is AD CS, Microsoft's service for managing digital certificates.

While examining LDAPS connections, I identified the internal certification authority used by both domain controllers.

A PKI integrated with Active Directory introduces additional security scenarios, including certificate template misconfigurations, enrollment permissions and abuse of certificate-based authentication.

Under certain conditions, these configurations can contribute to privilege escalation and domain identity compromise.

## Attack Paths and CTF Scenarios

One of the most interesting aspects of GOAD is the opportunity to study vulnerabilities and misconfigurations not as isolated issues, but as components of a potential compromise chain.

A typical Active Directory CTF scenario may involve several stages:

1. Initial reconnaissance.
2. Identity and service enumeration.
3. Initial access.
4. Credential abuse.
5. Privilege escalation.
6. Lateral movement.
7. Domain compromise.

Tools such as BloodHound, Impacket, NetExec and Certipy can help explore these stages by examining relationships between identities, systems, permissions and services.

In my lab, enumeration identified several concrete attack surfaces and relevant configurations, establishing a foundation for these offensive scenarios. The advanced techniques represent opportunities for further investigation, not demonstrated compromises.

Full domain compromise was not a success criterion for this project. The goal was to understand the infrastructure, its weaknesses and potential attack paths.

## From Red Team to Blue Team

The value of an environment such as GOAD extends beyond penetration testing.

The ability to generate controlled offensive activity also makes it interesting for detection engineering and defensive use case development.

| Technique | Potential telemetry |
| --- | --- |
| Password Spraying | Windows Event ID 4625, 4771 |
| Kerberoasting | Windows Event ID 4769 |
| AS-REP Roasting | Windows Event ID 4768 |
| SMB Access | Windows Event ID 5140, 5145 |
| Process Execution | Windows Event ID 4688 |
| AD Object Modification | Windows Event ID 5136 |
| Certificate Enrollment | Windows Event ID 4886, 4887 |

When properly collected and correlated through a SIEM such as Splunk, these events can support detection development, dashboards and Purple Team scenarios. Their availability depends on audit policies, and a single event does not establish that an attack occurred.

Combining offensive and defensive security is a potential extension of this type of lab.

## Infrastructure Lifecycle

At the end of the exercise, I saved backups of the virtual machines and Windows Server template, documented the configurations and completed the rollback of dedicated resources.

The environment is now archived for potential future restoration, without keeping intentionally vulnerable infrastructure permanently active or consuming unnecessary HomeLab resources.

## Final Thoughts

Building this lab allowed me to combine several areas of cybersecurity in one project: Infrastructure as Code, identity security, Active Directory penetration testing and infrastructure management.

The most interesting aspect was observing how configurations, protocols and permissions interact and contribute to the overall security of an enterprise environment.

GOAD offers an excellent opportunity to study these dynamics through practical experience, moving beyond theory and working directly with realistic Active Directory infrastructure.

The ability to independently build, analyze, modify and restore the environment makes this approach particularly interesting for anyone with a HomeLab who wants to explore enterprise infrastructure security.

## References

- [GOAD — Game of Active Directory](https://github.com/Orange-Cyberdefense/GOAD)
- [Proxmox VE](https://www.proxmox.com/en/proxmox-virtual-environment/overview)
- [BloodHound](https://github.com/SpecterOps/BloodHound)
- [Impacket](https://github.com/fortra/impacket)
- [NetExec](https://github.com/Pennyw0rth/NetExec)
- [MITRE ATT&CK](https://attack.mitre.org/)
