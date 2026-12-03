import React from 'react';
import type { DashboardTab, RecommendationItem, StudentSkill } from '../../types';
import { TechStackBadge } from '../common/TechStackBadge';
import { computeStackSkillCoverage } from './skillMatchUtils';

interface RecommendationSummaryHeroProps {
  topRecommendation?: RecommendationItem;
  totalStacks: number;
  studentSkills: StudentSkill[];
  onInspectTop: (stack: RecommendationItem) => void;
  onNavigate: (tab: DashboardTab) => void;
}

export const RecommendationSummaryHero: React.FC<RecommendationSummaryHeroProps> = ({
  topRecommendation,
  totalStacks,
  studentSkills,
  onInspectTop,
  onNavigate,
}) => {
  if (!topRecommendation) return null;

  const coverage = computeStackSkillCoverage(topRecommendation.technologies, studentSkills);

  return (
    <div className="bg-gradient-to-br from-[#0B0F19] via-[#131B2E] to-[#1E1B4B] text-white rounded-3xl p-5 sm:p-7 shadow-lg relative overflow-hidden border border-slate-800/80">
      <div className="absolute -top-12 -right-12 w-72 h-72 bg-indigo-500/15 rounded-full blur-3xl pointer-events-none" />
      <div className="absolute -bottom-12 left-1/3 w-64 h-64 bg-emerald-500/10 rounded-full blur-3xl pointer-events-none" />

      <div className="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
        {/* Left: Primary Recommendation Summary */}
        <div className="lg:col-span-8 space-y-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-400/30">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
              #1 Primary AI Recommendation
            </span>
            <span className="px-2.5 py-1 rounded-full text-[11px] font-medium bg-white/10 text-slate-300 border border-white/10">
              {totalStacks} Stacks Evaluated by Random Forest
            </span>
          </div>

          <div>
            <h2 className="text-xl sm:text-2xl font-extrabold tracking-tight text-white">
              {topRecommendation.title}
            </h2>
            <p className="text-xs sm:text-sm text-slate-300 mt-1.5 leading-relaxed max-w-2xl">
              {topRecommendation.summary ?? topRecommendation.whyRecommendedSnippet}
            </p>
          </div>

          <div className="flex flex-wrap gap-1.5 pt-1">
            {topRecommendation.technologies.map((tech) => (
              <TechStackBadge key={tech.name} name={tech.name} category={tech.category} size="sm" />
            ))}
          </div>

          <div className="flex flex-wrap items-center gap-2.5 pt-2">
            <button
              type="button"
              onClick={() => onInspectTop(topRecommendation)}
              className="btn-interactive px-4 py-2 bg-gradient-to-r from-indigo-600 to-blue-600 hover:from-indigo-500 hover:to-blue-500 text-white rounded-xl text-xs font-semibold shadow-md shadow-indigo-600/25 transition cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400"
            >
              Inspect Architecture & Roadmap
            </button>
            <button
              type="button"
              onClick={() => onNavigate('compare')}
              className="btn-interactive px-3.5 py-2 bg-white/10 hover:bg-white/15 text-slate-100 border border-white/15 rounded-xl text-xs font-semibold transition cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400"
            >
              ⇄ Compare Top Stacks
            </button>
            <button
              type="button"
              onClick={() => onNavigate('explanation')}
              className="btn-interactive px-3.5 py-2 bg-slate-900/70 hover:bg-slate-800 text-indigo-300 border border-indigo-400/30 rounded-xl text-xs font-semibold transition cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400"
            >
              Open Full SHAP Report →
            </button>
          </div>
        </div>

        {/* Right: Compatibility Score & Profile Overlap Gauge */}
        <div className="lg:col-span-4 bg-white/5 backdrop-blur-xs border border-white/10 rounded-2xl p-4 sm:p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-widest text-slate-400 block">
                Match Compatibility
              </span>
              <span className="text-3xl font-extrabold font-mono text-emerald-400 tracking-tight">
                {topRecommendation.matchScore}%
              </span>
            </div>
            <div className="text-right">
              <span className="text-[10px] font-bold uppercase tracking-widest text-slate-400 block">
                Prep Horizon
              </span>
              <span className="text-sm font-bold font-mono text-white">
                {topRecommendation.estimatedTimeToLearn}
              </span>
              <span className="block text-[11px] text-indigo-300 font-medium">
                {topRecommendation.difficulty} Track
              </span>
            </div>
          </div>

          <div>
            <div className="flex items-center justify-between text-[11px] mb-1.5">
              <span className="text-slate-300 font-medium">Current Skill Overlap</span>
              <span className="font-mono font-bold text-indigo-300">
                {coverage.matchedCount}/{coverage.totalCount} tools ({coverage.coveragePercent}%)
              </span>
            </div>
            <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
              <div
                className="h-2 rounded-full bg-gradient-to-r from-emerald-400 to-indigo-400 transition-all duration-700"
                style={{ width: `${coverage.coveragePercent}%` }}
              />
            </div>
          </div>

          <div className="text-[11px] text-slate-300 border-t border-white/10 pt-3 flex items-center justify-between">
            <span>Target Role Focus:</span>
            <span className="font-semibold text-white truncate max-w-[175px]">
              {topRecommendation.targetRoles[0]}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
};
