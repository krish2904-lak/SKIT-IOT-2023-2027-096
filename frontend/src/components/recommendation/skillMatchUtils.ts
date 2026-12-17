import type { StudentSkill, TechCategory, TechItem } from '../../types';

const TECH_KEYWORD_ALIASES: Record<string, string[]> = {
  'react.js': ['react'],
  'react dashboard': ['react'],
  'react.js client': ['react'],
  'typescript': ['typescript', 'javascript / typescript'],
  'tailwind css': ['tailwind', 'html', 'css', 'react'],
  'node.js & express': ['node', 'express', 'javascript'],
  'mongodb': ['mongo', 'dbms', 'database'],
  'postgresql': ['postgres', 'sql', 'dbms', 'database'],
  'postgresql & advanced sql': ['postgres', 'sql', 'dbms', 'database'],
  'influxdb': ['influx', 'dbms', 'database', 'iot'],
  'sqlite / drift': ['sqlite', 'sql', 'dbms'],
  'esp32 / mqtt': ['iot', 'esp32', 'mqtt', 'computer networks'],
  'c / c++ & python': ['c++', 'c ', 'python'],
  'python (fastapi)': ['python', 'fastapi'],
  'python & pandas': ['python', 'pandas'],
  'python security tools': ['python', 'networks'],
  'docker & aws basics': ['docker', 'aws', 'cloud'],
  'git & version control': ['git'],
  'github actions': ['git'],
};

/**
 * Finds a student skill matching a recommended stack technology item.
 */
export function findMatchingStudentSkill(
  tech: TechItem,
  studentSkills: StudentSkill[]
): StudentSkill | undefined {
  if (!studentSkills.length) return undefined;

  const techKey = tech.name.toLowerCase();
  const aliases = TECH_KEYWORD_ALIASES[techKey] ?? [techKey.split(/[(&/]/)[0].trim()];

  return studentSkills.find((skill) => {
    const skillLower = skill.name.toLowerCase();
    if (skillLower.includes(techKey) || techKey.includes(skillLower)) {
      return true;
    }
    return aliases.some((alias) => alias.length >= 2 && skillLower.includes(alias));
  });
}

/**
 * Computes how many technologies in a recommended stack overlap with the student's profile.
 */
export function computeStackSkillCoverage(
  technologies: TechItem[],
  studentSkills: StudentSkill[]
): { matchedCount: number; totalCount: number; coveragePercent: number } {
  const totalCount = technologies.length;
  if (totalCount === 0) {
    return { matchedCount: 0, totalCount: 0, coveragePercent: 0 };
  }

  const matchedCount = technologies.filter((tech) =>
    Boolean(findMatchingStudentSkill(tech, studentSkills))
  ).length;

  return {
    matchedCount,
    totalCount,
    coveragePercent: Math.round((matchedCount / totalCount) * 100),
  };
}

export const TECH_LAYER_META: Record<
  TechCategory,
  { label: string; subtitle: string; accentBorder: string; headerBg: string; dotColor: string }
> = {
  Frontend: {
    label: 'Frontend & User Interface',
    subtitle: 'Client-side rendering, state management, and responsive UI',
    accentBorder: 'border-indigo-200/80',
    headerBg: 'bg-indigo-50/70 text-indigo-800',
    dotColor: 'bg-indigo-500',
  },
  Backend: {
    label: 'Backend & API Services',
    subtitle: 'Server runtime, business logic, firmware, and REST/RPC endpoints',
    accentBorder: 'border-emerald-200/80',
    headerBg: 'bg-emerald-50/70 text-emerald-800',
    dotColor: 'bg-emerald-500',
  },
  Database: {
    label: 'Data Persistence & Storage',
    subtitle: 'Relational, document, and time-series data engines',
    accentBorder: 'border-amber-200/80',
    headerBg: 'bg-amber-50/70 text-amber-800',
    dotColor: 'bg-amber-500',
  },
  DevOps: {
    label: 'Cloud, DevOps & Security',
    subtitle: 'Containers, orchestration, CI/CD pipelines, and hardening',
    accentBorder: 'border-violet-200/80',
    headerBg: 'bg-violet-50/70 text-violet-800',
    dotColor: 'bg-violet-500',
  },
  AI_ML: {
    label: 'AI, Machine Learning & Analytics',
    subtitle: 'Model training, feature pipelines, and data processing',
    accentBorder: 'border-rose-200/80',
    headerBg: 'bg-rose-50/70 text-rose-800',
    dotColor: 'bg-rose-500',
  },
  IoT: {
    label: 'IoT Hardware & Edge Telemetry',
    subtitle: 'Microcontrollers, sensor protocols, and edge brokers',
    accentBorder: 'border-cyan-200/80',
    headerBg: 'bg-cyan-50/70 text-cyan-800',
    dotColor: 'bg-cyan-500',
  },
};
