import stack from '../../src/data/tech-stack.json';
import type { Lang } from '@content/translations/ui';

interface MarqueeItem {
  label: string;
  nodeId?: string;
}
interface MarqueeGroup {
  id: string;
  title: Record<Lang, string>;
  color: string;
  items: MarqueeItem[];
}

const byLabel = new Map(stack.nodes.map((node) => [node.label.trim(), node]));
const fromStack = (name: string, label = name): MarqueeItem => {
  const node = byLabel.get(name);
  if (!node) throw new Error(`Unknown Draw.io node in the homepage marquee: ${name}`);
  return { label, nodeId: node.id };
};
// These broader technologies were already present in the homepage ticker.
const additional = (label: string): MarqueeItem => ({ label });

export const stackMarqueeGroups: MarqueeGroup[] = [
  {
    id: 'infrastructure',
    title: { it: 'Infrastruttura e sistemi', en: 'Infrastructure & systems' },
    color: 'var(--color-accent)',
    items: ['Linux', 'Proxmox', 'Docker', 'Bash'].map((name) => fromStack(name)),
  },
  {
    id: 'cloud',
    title: { it: 'Reti e cloud', en: 'Networks & cloud' },
    color: 'var(--color-cat-cloud)',
    items: [
      ...['Ubiquiti', 'Tailscale', 'Cloudflare', 'Google Cloud'].map((name) => fromStack(name)),
      ...['AWS', 'Azure', 'Oracle Cloud (OCI)'].map(additional),
      ...['RunPod', 'Vercel'].map((name) => fromStack(name)),
    ],
  },
  {
    id: 'security',
    title: { it: 'Sicurezza e monitoraggio', en: 'Security & monitoring' },
    color: 'var(--color-cat-security)',
    items: [
      ...['Splunk', 'Wazuh', 'PatchMon', 'UpTime'].map((name) => fromStack(name)),
      ...['Wiz', 'Zero Trust'].map(additional),
      ...['Owasp', 'CVE'].map((name) => fromStack(name)),
      fromStack('Kali', 'Kali Linux'),
      ...['Hack The Box (HTB)', 'TryHackMe'].map((name) => fromStack(name)),
    ],
  },
  {
    id: 'automation',
    title: { it: 'Automazione e integrazioni', en: 'Automation & integrations' },
    color: 'var(--color-cat-automation)',
    items: ['Terraform', 'Ansible', 'n8n', 'Zapier', 'HomeAssistant'].map((name) => fromStack(name)),
  },
  {
    id: 'ai',
    title: { it: 'AI e LLM', en: 'AI & LLMs' },
    color: 'var(--color-cat-ai)',
    items: [
      ...['NVIDIA', 'Hermes AI', 'Ollama'].map((name) => fromStack(name)),
      additional('vLLM'),
      ...['OpenAI', 'Anthropic', 'HuggingFace', 'PolyStrata'].map((name) => fromStack(name)),
      ...['RAG', 'MCP'].map(additional),
    ],
  },
  {
    id: 'development',
    title: { it: 'Sviluppo e progettazione', en: 'Development & design' },
    color: 'var(--color-cat-tool)',
    items: ['GitHub', '3D Modeling'].map((name) => fromStack(name)),
  },
];

const items = stackMarqueeGroups.flatMap((group) => group.items);
const represented = items.flatMap((item) => item.nodeId ? [item.nodeId] : []);
const missing = stack.nodes.filter((node) => !represented.includes(node.id));
if (missing.length || new Set(represented).size !== represented.length) {
  throw new Error(`Homepage marquee must include each Draw.io node exactly once. Missing: ${missing.map((node) => node.label.trim()).join(', ')}`);
}
if (new Set(items.map((item) => item.label.toLowerCase())).size !== items.length) {
  throw new Error('Duplicate technology in the homepage marquee');
}

export const stackMarqueeItemCount = items.length;
