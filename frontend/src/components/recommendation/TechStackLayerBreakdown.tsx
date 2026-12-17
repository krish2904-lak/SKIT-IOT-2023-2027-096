import React, { useState } from 'react';
import type { SkillSource, StudentSkill, TechCategory, TechItem } from '../../types';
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

type CoverageFilter = 'ALL' | 'MATCHED' | 'TO_LEARN';

const LAYER_ORDER: TechCategory[] = ['Frontend', 'Backend', 'Database', 'DevOps', 'AI_ML', 'IoT'];

const SOURCE_LABELS: Record<SkillSource, { label: string; style: string }> = {
  ERP_COURSEWORK: {
    label: 'ERP Verified',
    style: 'bg-blue-50 text-blue-700 border-blue-200',
  },
  RESUME_PARSED: {
    label: 'Resume',
    style: 'bg-purple-50 text-purple-700 border-purple-200',
  },
  SELF_REPORTED: {
    label: 'Self-Rated',
    style: 'bg-slate-100 text-slate-600 border-slate-200',
  },
};

export const TechStackLayerBreakdown: React.FC<TechStackLayerBreakdownProps> = ({
  technologies,
  studentSkills,
}) => {
  const [coverageFilter, setCoverageFilter] = useState<CoverageFilter>('ALL');
  const [highlightedLayer, setHighlightedLayer] = useState<TechCategory | 'ALL'>('ALL');

  const coverage = computeStackSkillCoverage(technologies, studentSkills);

  // Group technologies by architectural layer
  const allGroups = LAYER_ORDER.map((category) => ({
    category,
    meta: TECH_LAYER_META[category],
    items: technologies.filter((t) => t.category === category),
  })).filter((group) => group.items.length > 0);

  const visibleGroups = allGroups
    .filter((group) => highlightedLayer === 'ALL' || group.category === highlightedLayer)
    .map((group) => ({
      ...group,
      items: group.items.filter((tech) => {
        const matched = Boolean(findMatchingStudentSkill(tech, studentSkills));
        if (coverageFilter === 'MATCHED') return matched;
        if (coverageFilter === 'TO_LEARN') return !matched;
        return true;
      }),
    }))
    .filter((group) => group.items.length > 0);

  return (
    <div className="space-y-4">
      {/* Header, Readiness Bar & Interactive Filters */}
      <div className="bg-slate-50/90 border border-slate-200/80 rounded-2xl p-4 space-y-3.5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5">
          <div>
            <span className="text-[10px] font-bold text-indigo-600 uppercase tracking-widest">
              Full Architecture Breakdown
            </span>
            <h4 className="text-sm font-bold text-slate-900 mt-0.5">
              {technologies.length} Core Technologies Across {allGroups.length} Stack Layers
            </h4>
          </div>

          <div className="flex flex-wrap items-center gap-1.5 text-xs">
            <button
              type="button"
              onClick={() => setCoverageFilter('ALL')}
              className={`px-2.5 py-1 rounded-lg font-semibold border transition cursor-pointer ${
                coverageFilter === 'ALL'
                  ? 'bg-slate-900 text-white border-slate-900 shadow-2xs'
                  : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-100'
              }`}
            >
              All ({coverage.totalCount})
            </button>
            <button
              type="button"
              onClick={() => setCoverageFilter('MATCHED')}
              className={`px-2.5 py-1 rounded-lg font-semibold border transition cursor-pointer ${
                coverageFilter === 'MATCHED'
                  ? 'bg-emerald-600 text-white border-emerald-600 shadow-2xs'
                  : 'bg-emerald-50 text-emerald-700 border-emerald-200 hover:bg-emerald-100'
              }`}
            >
              ✓ In Profile ({coverage.matchedCount})
            </button>
            <button
              type="button"
              onClick={() => setCoverageFilter('TO_LEARN')}
              className={`px-2.5 py-1 rounded-lg font-semibold border transition cursor-pointer ${
                coverageFilter === 'TO_LEARN'
                  ? 'bg-amber-600 text-white border-amber-600 shadow-2xs'
                  : 'bg-amber-50 text-amber-700 border-amber-200 hover:bg-amber-100'
              }`}
            >
              + To Learn ({coverage.totalCount - coverage.matchedCount})
            </button>
          </div>
        </div>

        {/* Stack Readiness Progress Bar */}
        <div>
          <div className="flex items-center justify-between text-[11px] mb-1">
            <span className="text-slate-600 font-medium">Profile Readiness for This Architecture</span>
            <span className="font-mono font-bold text-indigo-700">
              {coverage.coveragePercent}% Ready ({coverage.matchedCount}/{coverage.totalCount})
            </span>
          </div>
          <div className="w-full h-2 bg-slate-200/80 rounded-full overflow-hidden">
            <div
              className="h-2 rounded-full bg-gradient-to-r from-emerald-500 via-teal-500 to-indigo-600 transition-all duration-500"
              style={{ width: `${coverage.coveragePercent}%` }}
            />
          </div>
        </div>

        {/* Visual Architecture Pipeline Strip (Click layer to isolate) */}
        <div className="pt-1">
          <div className="text-[10px] font-bold text-slate-400 uppercase tracking-wider mb-1.5">
            Architecture Flow (Click a layer to focus)
          </div>
          <div className="flex flex-wrap items-center gap-1.5">
            {allGroups.map((group, idx) => {
              const isFocused = highlightedLayer === group.category;
              return (
                <React.Fragment key={group.category}>
                  <button
                    type="button"
                    onClick={() =>
                      setHighlightedLayer((prev) =>
                        prev === group.category ? 'ALL' : group.category
                      )
                    }
                    className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[11px] font-semibold border transition cursor-pointer ${
                      isFocused
                        ? 'bg-indigo-600 text-white border-indigo-600 shadow-xs'
                        : 'bg-white text-slate-700 border-slate-200 hover:border-indigo-300 hover:text-indigo-700'
                    }`}
                  >
                    <span
                      className={`w-1.5 h-1.5 rounded-full ${
                        isFocused ? 'bg-white' : group.meta.dotColor
                      }`}
                    />
                    <span>{group.category.replace('_', '/')}</span>
                    <span
                      className={`text-[10px] font-mono ${
                        isFocused ? 'text-indigo-100' : 'text-slate-400'
                      }`}
                    >
                      ({group.items.length})
                    </span>
                  </button>
                  {idx < allGroups.length - 1 && (
                    <span className="text-slate-300 text-xs select-none" aria-hidden="true">
                      →
                    </span>
                  )}
                </React.Fragment>
              );
            })}
            {highlightedLayer !== 'ALL' && (
              <button
                type="button"
                onClick={() => setHighlightedLayer('ALL')}
                className="text-[11px] font-semibold text-indigo-600 hover:text-indigo-800 ml-1 cursor-pointer underline underline-offset-2"
              >
                Show all layers
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Layered Cards */}
      {visibleGroups.length === 0 ? (
        <div className="p-6 text-center rounded-2xl border border-dashed border-slate-200 bg-slate-50/50 text-xs text-slate-500 space-y-2">
          <p className="font-semibold text-slate-700">
            No tools in this view match the current filter.
          </p>
          <button
            type="button"
            onClick={() => {
              setCoverageFilter('ALL');
              setHighlightedLayer('ALL');
            }}
            className="px-3 py-1 bg-white border border-slate-200 rounded-lg text-indigo-600 font-semibold hover:bg-indigo-50 cursor-pointer"
          >
            Reset Layer Filters
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-3">
          {visibleGroups.map(({ category, meta, items }) => (
            <div
              key={category}
              className={`rounded-2xl border ${meta.accentBorder} bg-white overflow-hidden shadow-2xs transition-all`}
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
                  const sourceMeta = matchedSkill ? SOURCE_LABELS[matchedSkill.source] : null;
                  return (
                    <div
                      key={tech.name}
                      className="px-4 py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 hover:bg-slate-50/60 transition-colors"
                    >
                      <div className="space-y-1">
                        <div className="flex items-center gap-2 flex-wrap">
                          <TechStackBadge name={tech.name} category={tech.category} size="sm" />
                          {sourceMeta && (
                            <span
                              className={`text-[10px] font-semibold px-2 py-0.5 rounded-md border ${sourceMeta.style}`}
                            >
                              {sourceMeta.label}
                            </span>
                          )}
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
                          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-[11px] font-semibold bg-amber-50/80 text-amber-800 border border-amber-200/80">
                            <span>+ Skill to Acquire</span>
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
      )}
    </div>
  );
};
