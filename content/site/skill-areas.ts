import type { Lang } from '@content/translations/ui';
import type { WritingCategory } from '@content/site/writing-categories';

type Localized = Record<Lang, string>;
export interface SkillArea {
  id: string;
  title: Localized;
  shortTitle: Localized;
  color: string;
  activities: Localized[];
  tools: string[];
  writingCategory: WritingCategory;
  categories: string[];
}
const d = (it: string, en: string): Localized => ({ it, en });

export const skillAreas: SkillArea[] = [
  {
    id: 'security',
    title: d('Sicurezza', 'Security'),
    shortTitle: d('Sicurezza', 'Security'),
    color: 'var(--color-cat-security)',
    activities: [
      d('Analisi di log e alert per ricostruire eventi e indagare anomalie.', 'Log and alert analysis to reconstruct events and investigate anomalies.'),
      d('Valutazione dei controlli di sicurezza, analisi delle vulnerabilità e priorità di intervento.', 'Security control assessments, vulnerability analysis and remediation priorities.'),
      d('Hardening di sistemi e servizi, gestione degli accessi e segmentazione di rete.', 'System and service hardening, access management and network segmentation.'),
    ],
    tools: ['Splunk', 'Wazuh', 'Wiz', 'Cloudflare Zero Trust'],
    writingCategory: 'security',
    categories: ['Security & Zero Trust', 'Observability & Analytics'],
  },
  {
    id: 'cloud',
    title: d('Cloud', 'Cloud'),
    shortTitle: d('Cloud', 'Cloud'),
    color: 'var(--color-cat-cloud)',
    activities: [
      d('Progettazione e configurazione di ambienti cloud per applicazioni, servizi e dati.', 'Cloud environment design and configuration for applications, services and data.'),
      d('Gestione di reti, identità e permessi di accesso alle risorse.', 'Network, identity and access permission management.'),
      d('Inventario delle risorse, backup e replica tra cloud e infrastruttura locale.', 'Resource inventories, backups and replication between cloud and local infrastructure.'),
    ],
    tools: ['Google Cloud', 'AWS', 'Oracle Cloud', 'OIDC'],
    writingCategory: 'cloud',
    categories: ['Cloud Platforms & Architecture'],
  },
  {
    id: 'infrastructure',
    title: d('Sistemi e reti', 'Systems & networks'),
    shortTitle: d('Sistemi e reti', 'Systems & networks'),
    color: 'var(--color-cat-tool)',
    activities: [
      d('Amministrazione di sistemi Linux e Windows, macchine virtuali e container.', 'Administration of Linux and Windows systems, virtual machines and containers.'),
      d('Configurazione di reti, DNS e VPN per collegare e raggiungere i servizi.', 'Network, DNS and VPN configuration to connect and access services.'),
      d('Monitoraggio, aggiornamenti e diagnosi di problemi di sistema e rete.', 'Monitoring, updates and troubleshooting across systems and networks.'),
    ],
    tools: ['Linux', 'Proxmox', 'Docker', 'Cloudflare', 'Tailscale', 'Bash'],
    writingCategory: 'cloud',
    categories: ['Networking & Edge', 'Infrastructure & Operations'],
  },
  {
    id: 'automation',
    title: d('Automazione', 'Automation'),
    shortTitle: d('Automazione', 'Automation'),
    color: 'var(--color-cat-automation)',
    activities: [
      d('Workflow che collegano applicazioni e servizi tramite API e webhook.', 'Workflows connecting applications and services through APIs and webhooks.'),
      d('Archiviazione di documenti, pubblicazione di contenuti e invio di notifiche.', 'Document archiving, content publishing and automated notifications.'),
      d('Script e processi pianificati, con gestione di credenziali ed errori.', 'Scripts and scheduled processes, including credential and error handling.'),
    ],
    tools: ['n8n', 'Zapier', 'Make', 'Python', 'GitHub Actions'],
    writingCategory: 'automation',
    categories: ['Automation & Orchestration'],
  },
  {
    id: 'ai',
    title: d('AI', 'AI'),
    shortTitle: d('AI', 'AI'),
    color: 'var(--color-cat-ai)',
    activities: [
      d('Assistenti e agenti integrati con applicazioni, API e strumenti tramite MCP.', 'Assistants and agents integrated with applications, APIs and tools through MCP.'),
      d('Ricerca e consultazione di documenti con RAG, embedding e database vettoriali.', 'Document search and retrieval using RAG, embeddings and vector databases.'),
      d('Sperimentazione con modelli locali, valutazione delle risposte e test di sicurezza.', 'Local model experiments, response evaluation and security testing.'),
    ],
    tools: ['Ollama', 'OpenAI', 'Qdrant', 'MCP', 'Hugging Face'],
    writingCategory: 'ai',
    categories: ['AI & Machine Intelligence'],
  },
  {
    id: 'development',
    title: d('Sviluppo', 'Development'),
    shortTitle: d('Sviluppo', 'Development'),
    color: 'var(--color-accent)',
    activities: [
      d('Applicazioni web e desktop, app Android ed estensioni per il browser.', 'Web and desktop applications, Android apps and browser extensions.'),
      d('Sviluppo di interfacce, API e integrazioni con database e servizi esterni.', 'Interfaces, APIs and integrations with databases and external services.'),
      d('Versionamento del codice, test, distribuzione e manutenzione delle applicazioni.', 'Code versioning, testing, deployment and application maintenance.'),
    ],
    tools: ['Astro', 'TypeScript', 'Git', 'GitHub', 'Cloudflare', 'WordPress'],
    writingCategory: 'development',
    categories: ['DevOps & Platform Engineering', 'Software Development & Digital Platforms', 'Professional & Core Skills'],
  },
];
