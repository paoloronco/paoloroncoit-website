export const writingCategoryIds = ['security', 'ai', 'cloud', 'automation', 'development', 'hardware'] as const;
export type WritingCategory = (typeof writingCategoryIds)[number];

export const writingCategories: Record<WritingCategory, { it: string; en: string }> = {
  security: { it: 'Cybersecurity', en: 'Cybersecurity' },
  ai: { it: 'AI & LLM', en: 'AI & LLM' },
  cloud: { it: 'Cloud & Homelab', en: 'Cloud & Homelab' },
  automation: { it: 'Automazione', en: 'Automation' },
  development: { it: 'Software & Web', en: 'Software & Web' },
  hardware: { it: 'Hardware & IoT', en: 'Hardware & IoT' },
};
