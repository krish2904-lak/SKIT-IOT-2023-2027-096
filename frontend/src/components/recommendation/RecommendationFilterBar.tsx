import React from 'react';
import type { DashboardTab } from '../../types';

export type SortOption = 'MATCH' | 'RANK' | 'PREP';
export type DifficultyFilter = 'ALL' | 'Beginner' | 'Intermediate' | 'Advanced';
export type ViewLayoutMode = 'SPLIT' | 'GRID';

interface RecommendationFilterBarProps {
  searchKeyword: string;
  onSearchChange: (value: string) => void;
  selectedCategory: string;
  onCategoryChange: (category: string) => void;
  categories: string[];
  difficultyFilter: DifficultyFilter;
  onDifficultyChange: (difficulty: DifficultyFilter) => void;
  highMatchOnly: boolean;
  onHighMatchOnlyChange: (value: boolean) => void;
  sortBy: SortOption;
  onSortChange: (sort: SortOption) => void;
  viewMode: ViewLayoutMode;
  onViewModeChange: (mode: ViewLayoutMode) => void;
  totalMatches: number;
  onResetFilters: () => void;
  onNavigate: (tab: DashboardTab) => void;
}

export const RecommendationFilterBar: React.FC<RecommendationFilterBarProps> = ({
  searchKeyword,
  onSearchChange,
  selectedCategory,
  onCategoryChange,
  categories,
  difficultyFilter,
  onDifficultyChange,
  highMatchOnly,
  onHighMatchOnlyChange,
  sortBy,
  onSortChange,
  viewMode,
  onViewModeChange,
  totalMatches,
  onResetFilters,
  onNavigate,
}) => {
  const hasActiveFilters =
    Boolean(searchKeyword.trim()) ||
    selectedCategory !== 'All' ||
    difficultyFilter !== 'ALL' ||
    highMatchOnly;

  return (
    <div className="bg-white rounded-2xl border border-slate-200/90 p-4 sm:p-5 shadow-xs space-y-4">
      {/* Top Row: Title + Search + Sort + Layout Mode */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
        <div>
          <span className="text-[10px] font-bold text-indigo-600 uppercase tracking-widest">
            Tech-Stack Explorer ({totalMatches} Shown)
          </span>
          <h3 className="text-base font-extrabold text-slate-900 tracking-tight">
            Browse & Inspect Recommended Technology Stacks
          </h3>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* Live Search */}
          <div className="relative">
            <input
              type="text"
              value={searchKeyword}
              onChange={(e) => onSearchChange(e.target.value)}
              placeholder="Search stack, tool, or role..."
              className="pl-8 pr-7 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-xl text-slate-800 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 w-48 sm:w-56 transition-all"
            />
            <svg
              className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
              />
            </svg>
            {searchKeyword && (
              <button
                type="button"
                onClick={() => onSearchChange('')}
                className="absolute right-2 top-1.5 text-slate-400 hover:text-slate-600 text-xs px-1 cursor-pointer"
                aria-label="Clear search"
              >
                ✕
              </button>
            )}
          </div>

          {/* Difficulty Filter */}
          <select
            value={difficultyFilter}
            onChange={(e) => onDifficultyChange(e.target.value as DifficultyFilter)}
            className="px-3 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-xl text-slate-700 font-semibold focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 cursor-pointer"
            aria-label="Filter by difficulty"
          >
            <option value="ALL">Level: All</option>
            <option value="Intermediate">Intermediate</option>
            <option value="Advanced">Advanced</option>
            <option value="Beginner">Beginner</option>
          </select>

          {/* High Match Filter Toggle */}
          <button
            type="button"
            onClick={() => onHighMatchOnlyChange(!highMatchOnly)}
            className={`px-3 py-1.5 text-xs font-semibold rounded-xl border transition cursor-pointer ${
              highMatchOnly
                ? 'bg-emerald-600 text-white border-emerald-600 shadow-2xs'
                : 'bg-slate-50 text-slate-700 border-slate-200 hover:bg-slate-100'
            }`}
          >
            {highMatchOnly ? '✓ Match ≥ 80%' : 'Match ≥ 80%'}
          </button>

          {/* Sort Selector */}
          <select
            value={sortBy}
            onChange={(e) => onSortChange(e.target.value as SortOption)}
            className="px-3 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-xl text-slate-700 font-semibold focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 cursor-pointer"
            aria-label="Sort recommendations"
          >
            <option value="MATCH">Sort: Highest Match</option>
            <option value="RANK">Sort: Default Rank</option>
            <option value="PREP">Sort: Fastest Prep Time</option>
          </select>

          {/* Layout Mode Toggle */}
          <div className="flex items-center bg-slate-100 p-1 rounded-xl border border-slate-200/70">
            <button
              type="button"
              onClick={() => onViewModeChange('SPLIT')}
              className={`px-2.5 py-1 text-[11px] font-semibold rounded-lg transition cursor-pointer ${
                viewMode === 'SPLIT'
                  ? 'bg-white text-indigo-700 shadow-2xs font-bold'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Split Inspector
            </button>
            <button
              type="button"
              onClick={() => onViewModeChange('GRID')}
              className={`px-2.5 py-1 text-[11px] font-semibold rounded-lg transition cursor-pointer ${
                viewMode === 'GRID'
                  ? 'bg-white text-indigo-700 shadow-2xs font-bold'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              Catalog Grid
            </button>
          </div>

          {/* Compare Shortcut */}
          <button
            type="button"
            onClick={() => onNavigate('compare')}
            className="btn-interactive px-3 py-1.5 bg-[#0B0F19] hover:bg-slate-800 text-white rounded-xl text-xs font-semibold shadow-xs transition flex items-center gap-1.5 cursor-pointer"
          >
            <span>⇄ Compare Matrix</span>
          </button>
        </div>
      </div>

      {/* Bottom Row: Domain Track Pills + Clear Action */}
      <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-100">
        <div className="flex flex-wrap items-center gap-1.5">
          {categories.map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => onCategoryChange(cat)}
              className={`px-3 py-1 text-xs font-semibold rounded-lg transition-all cursor-pointer ${
                selectedCategory === cat
                  ? 'bg-indigo-600 text-white shadow-xs'
                  : 'bg-slate-100/80 text-slate-600 hover:bg-slate-200/70 hover:text-slate-900'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        {hasActiveFilters && (
          <button
            type="button"
            onClick={onResetFilters}
            className="text-xs font-semibold text-indigo-600 hover:text-indigo-800 cursor-pointer underline underline-offset-2"
          >
            Clear Filters
          </button>
        )}
      </div>
    </div>
  );
};
