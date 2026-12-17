import React from 'react';
import type { RecommendationItem, StudentSkill } from '../../types';
import { TechStackBadge } from '../common/TechStackBadge';
import { computeStackSkillCoverage } from './skillMatchUtils';

interface RecommendationCardProps {
  item: RecommendationItem;
  isSelected: boolean;
  isSaved: boolean;
  studentSkills: StudentSkill[];
  onSelect: (stack: RecommendationItem) => void;
  onBookmark: (stack: RecommendationItem) => void;
  compact?: boolean;
}

export const RecommendationCard: React.FC<RecommendationCardProps> = ({
  item,
  isSelected,
  isSaved,
  studentSkills,
  onSelect,
  onBookmark,
  compact = false,
}) => {
  const coverage = computeStackSkillCoverage(item.technologies, studentSkills);
  const previewLimit = compact ? 4 : 3;
  const visibleTechs = item.technologies.slice(0, previewLimit);
  const extraCount = Math.max(0, item.technologies.length - previewLimit);

  const matchBadgeStyle =
    item.matchScore >= 85
      ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
      : item.matchScore >= 70
        ? 'bg-indigo-50 text-indigo-700 border-indigo-200'
        : 'bg-amber-50 text-amber-700 border-amber-200';

  const progressGradient =
    item.matchScore >= 85
      ? 'from-emerald-500 to-teal-500'
      : item.matchScore >= 70
        ? 'from-indigo-500 to-blue-500'
        : 'from-amber-500 to-orange-500';

  return (
    <div
      onClick={() => onSelect(item)}
      className={`p-5 rounded-2xl border transition-all duration-200 cursor-pointer card-hover-lift flex flex-col justify-between gap-3 ${
        isSelected
          ? 'border-indigo-600 bg-white shadow-md ring-2 ring-indigo-500/20'
          : 'border-slate-200/90 bg-white hover:border-slate-300 shadow-xs'
      }`}
    >
      <div className="space-y-2.5">
        {/* Top Row: Rank & Match Score */}
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2 min-w-0">
            <span
              className={`px-2 py-0.5 rounded-md text-[10px] font-extrabold font-mono shrink-0 ${
                item.rank === 1
                  ? 'bg-indigo-600 text-white'
                  : 'bg-slate-100 text-slate-700 border border-slate-200'
              }`}
            >
              #{item.rank}
            </span>
            <span className="text-[11px] font-semibold text-slate-500 truncate">
              {item.category}
            </span>
          </div>

          <span
            className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-bold font-mono border shrink-0 ${matchBadgeStyle}`}
          >
            {item.matchScore}% Match
          </span>
        </div>

        {/* Title & Rationale */}
        <div>
          <h4 className="text-sm font-bold text-slate-900 tracking-tight leading-snug">
            {item.title}
          </h4>
          <p className="text-xs text-slate-500 line-clamp-2 mt-1 leading-relaxed">
            {item.whyRecommendedSnippet}
          </p>
        </div>

        {/* Visual Match Bar */}
        <div className="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden">
          <div
            className={`h-1.5 rounded-full bg-gradient-to-r ${progressGradient} transition-all duration-500`}
            style={{ width: `${item.matchScore}%` }}
          />
        </div>

        {/* Tech Badges Preview */}
        <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
          {visibleTechs.map((tech) => (
            <TechStackBadge key={tech.name} name={tech.name} category={tech.category} size="sm" />
          ))}
          {extraCount > 0 && (
            <span className="text-[11px] font-semibold text-slate-500 bg-slate-100 px-2 py-0.5 rounded-lg border border-slate-200">
              +{extraCount} more
            </span>
          )}
        </div>
      </div>

      {/* Footer Meta & Bookmark Action */}
      <div className="flex items-center justify-between pt-3 border-t border-slate-100 text-[11px] gap-2">
        <div className="flex items-center gap-2.5 text-slate-500 flex-wrap">
          <span>
            <strong className="text-slate-800 font-semibold">{item.estimatedTimeToLearn}</strong>
          </span>
          <span className="text-slate-300">•</span>
          <span className="font-medium text-indigo-700">
            {coverage.matchedCount}/{coverage.totalCount} skills matched
          </span>
        </div>

        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            onBookmark(item);
          }}
          className={`btn-interactive px-2.5 py-1 rounded-lg text-[11px] font-semibold transition cursor-pointer shrink-0 ${
            isSaved
              ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
              : 'bg-slate-100 hover:bg-slate-200/80 text-slate-700'
          }`}
        >
          {isSaved ? '✓ Saved' : '+ Save'}
        </button>
      </div>
    </div>
  );
};
