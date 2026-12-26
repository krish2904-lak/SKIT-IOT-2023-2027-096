import test from 'node:test';
import assert from 'node:assert/strict';

import {
  findMatchingStudentSkill,
  computeStackSkillCoverage,
  TECH_LAYER_META,
} from '../src/components/recommendation/skillMatchUtils.ts';
import { DOMAIN_CATALOG } from '../src/components/inputs/taxonomy.ts';
import type { StudentSkill, TechCategory, TechItem } from '../src/types/index.ts';

const sampleSkills: StudentSkill[] = [
  { name: 'React', level: 'ADVANCED', source: 'SELF_REPORTED' },
  { name: 'JavaScript / TypeScript', level: 'INTERMEDIATE', source: 'SELF_REPORTED' },
  { name: 'Python', level: 'ADVANCED', source: 'ERP_COURSEWORK' },
  { name: 'SQL', level: 'INTERMEDIATE', source: 'ERP_COURSEWORK' },
  { name: 'Docker', level: 'BEGINNER', source: 'RESUME_PARSED' },
];

test('findMatchingStudentSkill resolves direct and aliased technology matches', () => {
  assert.equal(findMatchingStudentSkill({ name: 'React.js', category: 'Frontend' }, sampleSkills)?.name, 'React');
  assert.equal(
    findMatchingStudentSkill({ name: 'TypeScript', category: 'Frontend' }, sampleSkills)?.name,
    'JavaScript / TypeScript'
  );
  assert.equal(
    findMatchingStudentSkill({ name: 'PostgreSQL & Advanced SQL', category: 'Database' }, sampleSkills)?.name,
    'SQL'
  );
  assert.equal(
    findMatchingStudentSkill({ name: 'Docker & AWS Basics', category: 'DevOps' }, sampleSkills)?.name,
    'Docker'
  );
  assert.equal(findMatchingStudentSkill({ name: 'Rust', category: 'Backend' }, sampleSkills), undefined);
  assert.equal(findMatchingStudentSkill({ name: 'React.js', category: 'Frontend' }, []), undefined);
});

test('computeStackSkillCoverage computes matched counts and rounded percentages', () => {
  const emptyCoverage = computeStackSkillCoverage([], sampleSkills);
  assert.deepEqual(emptyCoverage, { matchedCount: 0, totalCount: 0, coveragePercent: 0 });

  const stackTechs: TechItem[] = [
    { name: 'React.js', category: 'Frontend' },
    { name: 'Python (FastAPI)', category: 'Backend' },
    { name: 'PostgreSQL', category: 'Database' },
    { name: 'Kubernetes', category: 'DevOps' },
  ];

  const partial = computeStackSkillCoverage(stackTechs, sampleSkills);
  assert.deepEqual(partial, { matchedCount: 3, totalCount: 4, coveragePercent: 75 });

  const full = computeStackSkillCoverage(stackTechs.slice(0, 3), sampleSkills);
  assert.deepEqual(full, { matchedCount: 3, totalCount: 3, coveragePercent: 100 });
});

test('TECH_LAYER_META covers every supported TechCategory layer', () => {
  const expectedCategories: TechCategory[] = ['Frontend', 'Backend', 'Database', 'DevOps', 'AI_ML', 'IoT'];
  assert.deepEqual(Object.keys(TECH_LAYER_META).sort(), expectedCategories.sort());

  for (const cat of expectedCategories) {
    assert.ok(TECH_LAYER_META[cat].label.length > 0);
    assert.ok(TECH_LAYER_META[cat].subtitle.length > 0);
  }
});

test('DOMAIN_CATALOG defines unique domains with non-empty popular stacks', () => {
  assert.ok(DOMAIN_CATALOG.length >= 6);
  const ids = DOMAIN_CATALOG.map((item) => item.id);
  assert.equal(new Set(ids).size, ids.length);

  for (const domain of DOMAIN_CATALOG) {
    assert.ok(domain.name.trim().length > 0);
    assert.ok(domain.description.trim().length > 0);
    assert.ok(domain.popularStacks.length >= 3);
  }
});
