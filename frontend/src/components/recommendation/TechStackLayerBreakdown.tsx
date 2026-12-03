import React from 'react';
import type { StudentSkill, TechCategory, TechItem } from '../../types';
import { TechStackBadge } from '../common/TechStackBadge';
import {
  computeStackSkillCoverage,
  findMatchingStudentSkill,
  TECH_LAYER_META,
} from './skillMatchUtils';

interface TechStackLayerBreakdownProps {
  technologies: TechItem[];
  studentSkills: StudentSkill[];
}

const LAYER_ORDER: TechCategory[] = ['Frontend', 'Backend', 'Database', 'DevOps', 'AI_ML', 'IoT'];

export const TechStackLayerBreakdown: React.FC<TechStackLayerBreakdownProps> = ({
  technologies,
  studentSkills,
}) => {
  const coverage = computeStackSkillCoverage(technologies, studentSkills);

  // Group technologies by architectural layer
  const grouped = LAYER_ORDER.map((category) => ({
    category,
    meta: TECH_LAYER_META[category],
    items: technologies.filter((t) => t.category === category),
  })).filter((group) => group.items.length > 0);

  return (
    <div className="space-y-4">
      {/* Header & Coverage Summary */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 bg-slate-50/90 border border-slate-200/80 rounded-2xl p-4">
        <div>
          <span className="text-[10px] font-bold text-indigo-600 uppercase tracking-widest">
            Full Architecture Breakdown
          </span>
          <h4 className="text-sm font-bold text-slate-900 mt-0.5">
            {technologies.length} Core Technologies Across {grouped.length} Stack Layers
          </h4>
        </div>

        <div className="flex items-center gap-2.5 text-xs">
          <span className="px-2.5 py-1 rounded-lg bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold">
            ✓ {coverage.matchedCount} In Your Profile
          </span>
          <span className="px-2.5 py-1 rounded-lg bg-amber-50 text-amber-700 border border-amber-200 font-semibold">
            +{coverage.totalCount - coverage.matchedCount} To Learn
          </span>
        </div>
      </div>

      {/* Layered Cards */}
      <div className="grid grid-cols-1 gap-3">
        {grouped.map(({ category, meta, items }) => (
          <div
            key={category}
            className={`rounded-2xl border ${meta.accentBorder} bg-white overflow-hidden shadow-2xs`}
          >
            <div className={`px-4 py-2.5 flex items-center justify-between ${meta.headerBg}`}>
              <div className="flex items-center gap-2">
                <span className={`w-2 h-2 rounded-full ${meta.dotColor}`} />
                <span className="text-xs font-bold tracking-tight">{meta.label}</span>
              </div>
              <span className="text-[11px] font-medium opacity-80 hidden sm:inline">
                {meta.subtitle}
              </span>
            </div>

            <div className="divide-y divide-slate-100">
              {items.map((tech) => {
                const matchedSkill = findMatchingStudentSkill(tech, studentSkills);
                return (
                  <div
                    key={tech.name}
                    className="px-4 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 hover:bg-slate-50/60 transition-colors"
                  >
                    <div className="space-y-1">
                      <div className="flex items-center gap-2 flex-wrap">
                        <TechStackBadge name={tech.name} category={tech.category} size="sm" />
                      </div>
                      {tech.description && (
                        <p className="text-xs text-slate-500 leading-relaxed">{tech.description}</p>
                      )}
                    </div>

                    <div className="shrink-0">
                      {matchedSkill ? (
                        <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-emerald-50 text-emerald-700 border border-emerald-200">
                          <span>✓ Matched:</span>
                          <span className="font-mono">{matchedSkill.level}</span>
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-slate-100 text-slate-600 border border-slate-200">
                          <span>New Skill to Acquire</span>
                        </span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
