import React, { useMemo, useRef, useState } from 'react';
import type { DashboardTab, RecommendationItem, StackExplanation, StudentSkill } from '../types';
import { EmptyState } from '../components/common/EmptyState';
import { RecommendationSummaryHero } from '../components/recommendation/RecommendationSummaryHero';
import {
  RecommendationFilterBar,
  type DifficultyFilter,
  type SortOption,
  type ViewLayoutMode,
} from '../components/recommendation/RecommendationFilterBar';
import { RecommendationCard } from '../components/recommendation/RecommendationCard';
import { TechStackLayerBreakdown } from '../components/recommendation/TechStackLayerBreakdown';
import { LearningRoadmapTimeline } from '../components/recommendation/LearningRoadmapTimeline';
import { ShapWaterfallChart } from '../components/recommendation/ShapWaterfallChart';

interface RecommendationsPageProps {
  recommendations: RecommendationItem[];
  explanation: StackExplanation | null;
  studentSkills: StudentSkill[];
  isLoading?: boolean;
  onInspectStack: (stackId: string) => Promise<void>;
  onSelectStackForExplanation: (stackId: string) => void;
  onSaveToHistory: (stack: RecommendationItem) => Promise<void>;
  onNavigate: (tab: DashboardTab) => void;
}

const DOMAIN_CATEGORIES = [
  'All',
  'Full-Stack Web',
  'Internet of Things',
  'AI / ML',
  'Cloud',
  'Data Science',
  'Mobile',
  'Cybersecurity',
];

function parseMinWeeks(duration: string): number {
  const match = duration.match(/\d+/);
  return match ? Number(match[0]) : 99;
}

export const RecommendationsPage: React.FC<RecommendationsPageProps> = ({
  recommendations,
  explanation,
  studentSkills,
  isLoading = false,
  onInspectStack,
  onSelectStackForExplanation,
  onSaveToHistory,
  onNavigate,
}) => {
  const [selectedCategory, setSelectedCategory] = useState<string>('All');
  const [difficultyFilter, setDifficultyFilter] = useState<DifficultyFilter>('ALL');
  const [searchKeyword, setSearchKeyword] = useState<string>('');
  const [sortBy, setSortBy] = useState<SortOption>('MATCH');
  const [viewMode, setViewMode] = useState<ViewLayoutMode>('SPLIT');
  const [activeStackId, setActiveStackId] = useState<string>(
    recommendations[0]?.id ?? 'rec-001'
  );
  const [savedStackIds, setSavedStackIds] = useState<string[]>([]);
  const [savedFeedback, setSavedFeedback] = useState<string | null>(null);
  const [showShapInline, setShowShapInline] = useState(true);
  const [activeSubTab, setActiveSubTab] = useState<'ARCHITECTURE' | 'ROADMAP'>('ARCHITECTURE');
  const inspectorRef = useRef<HTMLDivElement>(null);

  const filtered = useMemo(() => {
    const query = searchKeyword.trim().toLowerCase();
    return recommendations
      .filter((r) => {
        const matchCat =
          selectedCategory === 'All' ||
          r.category.toLowerCase().includes(selectedCategory.toLowerCase());
        const matchDiff = difficultyFilter === 'ALL' || r.difficulty === difficultyFilter;
        const matchSearch =
          !query ||
          r.title.toLowerCase().includes(query) ||
          r.category.toLowerCase().includes(query) ||
          r.whyRecommendedSnippet.toLowerCase().includes(query) ||
          r.technologies.some((t) => t.name.toLowerCase().includes(query)) ||
          r.targetRoles.some((role) => role.toLowerCase().includes(query));
        return matchCat && matchDiff && matchSearch;
      })
      .sort((a, b) => {
        if (sortBy === 'MATCH') return b.matchScore - a.matchScore;
        if (sortBy === 'PREP') {
          return parseMinWeeks(a.estimatedTimeToLearn) - parseMinWeeks(b.estimatedTimeToLearn);
        }
        return a.rank - b.rank;
      });
  }, [recommendations, selectedCategory, difficultyFilter, searchKeyword, sortBy]);

  const currentStack =
    filtered.find((r) => r.id === activeStackId) ??
    recommendations.find((r) => r.id === activeStackId) ??
    filtered[0] ??
    recommendations[0];

  const handleSelectStack = (stack: RecommendationItem, switchToSplit = false) => {
    setActiveStackId(stack.id);
    void onInspectStack(stack.id);
    if (switchToSplit) {
      setViewMode('SPLIT');
      setTimeout(() => {
        inspectorRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 60);
    }
  };

  const handleBookmark = async (stack: RecommendationItem) => {
    if (!savedStackIds.includes(stack.id)) {
      await onSaveToHistory(stack);
      setSavedStackIds((prev) => [...prev, stack.id]);
      setSavedFeedback(`"${stack.title}" saved to your Career History!`);
      setTimeout(() => setSavedFeedback(null), 3000);
    }
  };

  const resetFilters = () => {
    setSelectedCategory('All');
    setDifficultyFilter('ALL');
    setSearchKeyword('');
    setSortBy('MATCH');
  };

  if (isLoading) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-52 bg-slate-200/80 rounded-3xl" />
        <div className="h-24 bg-slate-200/70 rounded-2xl" />
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          <div className="lg:col-span-5 space-y-4">
            <div className="h-44 bg-slate-200/70 rounded-2xl" />
            <div className="h-44 bg-slate-200/70 rounded-2xl" />
          </div>
          <div className="lg:col-span-7 h-96 bg-slate-200/70 rounded-2xl" />
        </div>
      </div>
    );
  }

  if (recommendations.length === 0) {
    return (
      <EmptyState
        title="No Tech-Stack Recommendations Generated Yet"
        description="Submit your domain interests, technical skills, and ERP coursework on the Profile & Inputs screen to generate personalized stack recommendations."
        actionText="Go to Skills & Preferences"
        onAction={() => onNavigate('profile-input')}
        secondaryText="Evaluated using Random Forest + TreeSHAP"
      />
    );
  }

  return (
    <div className="space-y-6 sm:space-y-7">
      {/* 1. Primary AI Recommendation Summary Hero */}
      <RecommendationSummaryHero
        topRecommendation={recommendations[0]}
        totalStacks={recommendations.length}
        studentSkills={studentSkills}
        onInspectTop={(stack) => handleSelectStack(stack, true)}
        onNavigate={onNavigate}
      />

      {/* 2. Search, Filter, Sort & View Mode Toolbar */}
      <RecommendationFilterBar
        searchKeyword={searchKeyword}
        onSearchChange={setSearchKeyword}
        selectedCategory={selectedCategory}
        onCategoryChange={setSelectedCategory}
        categories={DOMAIN_CATEGORIES}
        difficultyFilter={difficultyFilter}
        onDifficultyChange={setDifficultyFilter}
        sortBy={sortBy}
        onSortChange={setSortBy}
        viewMode={viewMode}
        onViewModeChange={setViewMode}
        totalMatches={filtered.length}
        onNavigate={onNavigate}
      />

      {/* Floating Save Feedback Banner */}
      {savedFeedback && (
        <div className="bg-emerald-50/90 border border-emerald-300 text-emerald-800 text-xs px-4 py-3 rounded-2xl flex items-center justify-between shadow-xs">
          <span className="flex items-center gap-2.5 font-medium">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            {savedFeedback}
          </span>
          <button
            type="button"
            onClick={() => onNavigate('history')}
            className="text-xs text-emerald-700 font-bold hover:text-emerald-900 cursor-pointer underline underline-offset-2"
          >
            View History →
          </button>
        </div>
      )}

      {/* 3. Filtered Results */}
      {filtered.length === 0 ? (
        <EmptyState
          title="No Matching Technology Stacks Found"
          description={`No recommended stacks matched your current filter criteria${searchKeyword ? ` ("${searchKeyword}")` : ''}. Try broadening the domain or difficulty filter.`}
          actionText="Reset All Filters"
          onAction={resetFilters}
        />
      ) : viewMode === 'GRID' ? (
        /* Catalog Grid Mode */
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-5">
          {filtered.map((item) => (
            <RecommendationCard
              key={item.id}
              item={item}
              isSelected={item.id === currentStack?.id}
              isSaved={savedStackIds.includes(item.id)}
              studentSkills={studentSkills}
              onSelect={(stack) => handleSelectStack(stack, true)}
              onBookmark={handleBookmark}
              compact
            />
          ))}
        </div>
      ) : (
        /* Split Inspector Mode */
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left Column: Ranked Stack Cards */}
          <div className="lg:col-span-5 space-y-3.5">
            <div className="flex items-center justify-between text-[11px] font-bold text-slate-400 uppercase tracking-widest px-1">
              <span>{filtered.length} Ranked Tech Stacks</span>
              <span>Click any stack to inspect</span>
            </div>

            <div className="space-y-3.5">
              {filtered.map((item) => (
                <RecommendationCard
                  key={item.id}
                  item={item}
                  isSelected={item.id === currentStack?.id}
                  isSaved={savedStackIds.includes(item.id)}
                  studentSkills={studentSkills}
                  onSelect={(stack) => handleSelectStack(stack, false)}
                  onBookmark={handleBookmark}
                />
              ))}
            </div>
          </div>

          {/* Right Column: Selected Stack Architecture, Roadmap & Inline SHAP */}
          <div ref={inspectorRef} className="lg:col-span-7 space-y-6">
            {currentStack && (
              <div className="bg-white rounded-2xl border border-slate-200/90 p-5 sm:p-6 shadow-xs space-y-5">
                {/* Stack Header */}
                <div className="flex flex-col sm:flex-row sm:items-start justify-between pb-4 border-b border-slate-100 gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="text-[10px] font-bold text-indigo-600 uppercase tracking-widest">
                        Rank #{currentStack.rank} • {currentStack.category}
                      </span>
                      {currentStack.stackCode && (
                        <span className="text-[10px] font-mono text-slate-500 bg-slate-100 px-2 py-0.5 rounded-md">
                          {currentStack.stackCode}
                        </span>
                      )}
                    </div>
                    <h3 className="text-xl font-extrabold text-slate-900 mt-1 tracking-tight">
                      {currentStack.title}
                    </h3>
                    <p className="text-xs text-slate-500 mt-1">
                      Match:{' '}
                      <strong className="text-emerald-700 font-mono">
                        {currentStack.matchScore}%
                      </strong>{' '}
                      • Difficulty:{' '}
                      <strong className="text-slate-800">{currentStack.difficulty}</strong> • Prep:{' '}
                      <strong className="text-slate-800 font-mono">
                        {currentStack.estimatedTimeToLearn}
                      </strong>
                    </p>
                  </div>

                  {/* Sub-Tab & SHAP Controls */}
                  <div className="flex flex-wrap items-center gap-2 shrink-0">
                    <div className="bg-slate-100/90 p-1 rounded-xl flex items-center text-xs border border-slate-200/60">
                      <button
                        type="button"
                        onClick={() => setActiveSubTab('ARCHITECTURE')}
                        className={`px-3 py-1 rounded-lg font-semibold transition cursor-pointer ${
                          activeSubTab === 'ARCHITECTURE'
                            ? 'bg-white text-indigo-700 shadow-xs font-bold'
                            : 'text-slate-600 hover:text-slate-900'
                        }`}
                      >
                        Stack Layers
                      </button>
                      <button
                        type="button"
                        onClick={() => setActiveSubTab('ROADMAP')}
                        className={`px-3 py-1 rounded-lg font-semibold transition cursor-pointer ${
                          activeSubTab === 'ROADMAP'
                            ? 'bg-white text-indigo-700 shadow-xs font-bold'
                            : 'text-slate-600 hover:text-slate-900'
                        }`}
                      >
                        3-Phase Roadmap
                      </button>
                    </div>

                    <button
                      type="button"
                      onClick={() => setShowShapInline((prev) => !prev)}
                      className="btn-interactive px-3 py-1.5 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 rounded-xl text-xs font-semibold border border-indigo-200 transition cursor-pointer"
                    >
                      {showShapInline ? 'Hide SHAP' : 'Show SHAP'}
                    </button>
                  </div>
                </div>

                {activeSubTab === 'ARCHITECTURE' ? (
                  <div className="space-y-5">
                    {/* Layered Technology Stack Breakdown */}
                    <TechStackLayerBreakdown
                      technologies={currentStack.technologies}
                      studentSkills={studentSkills}
                    />

                    {/* Target Industry Roles */}
                    <div>
                      <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider block mb-2">
                        Target Industry Career Roles:
                      </span>
                      <div className="flex flex-wrap gap-1.5">
                        {currentStack.targetRoles.map((role) => (
                          <span
                            key={role}
                            className="px-2.5 py-1 bg-slate-100 text-slate-700 rounded-lg text-xs font-semibold border border-slate-200/80"
                          >
                            {role}
                          </span>
                        ))}
                      </div>
                    </div>

                    {/* AI Rationale Callout */}
                    <div className="bg-indigo-50/50 border border-indigo-200/70 rounded-2xl p-4 text-xs text-slate-700">
                      <span className="font-bold text-indigo-950 block mb-1 tracking-tight">
                        Why the AI Model Prioritized This Stack:
                      </span>
                      <p className="leading-relaxed text-slate-700">
                        {currentStack.whyRecommendedSnippet}
                      </p>
                    </div>
                  </div>
                ) : (
                  <LearningRoadmapTimeline
                    stackId={currentStack.id}
                    stackTitle={currentStack.title}
                    estimatedTimeToLearn={currentStack.estimatedTimeToLearn}
                    roadmap={currentStack.roadmap ?? []}
                  />
                )}

                {/* Footer Action Links */}
                <div className="flex flex-wrap items-center justify-between gap-3 pt-3.5 border-t border-slate-100 text-xs">
                  <button
                    type="button"
                    onClick={() => onNavigate('compare')}
                    className="font-semibold text-indigo-600 hover:text-indigo-700 cursor-pointer"
                  >
                    ⇄ Compare in Side-by-Side Matrix →
                  </button>
                  <div className="flex items-center gap-4">
                    <button
                      type="button"
                      onClick={() => onSelectStackForExplanation(currentStack.id)}
                      className="font-semibold text-slate-700 hover:text-indigo-700 cursor-pointer"
                    >
                      Open Full SHAP Screen →
                    </button>
                    <button
                      type="button"
                      onClick={() => onNavigate('history')}
                      className="font-semibold text-indigo-600 hover:text-indigo-700 cursor-pointer"
                    >
                      View History →
                    </button>
                  </div>
                </div>
              </div>
            )}

            {/* Embedded Stack-Specific SHAP Feature Attribution Chart */}
            {showShapInline && explanation && currentStack && (
              <ShapWaterfallChart
                baseConfidence={explanation.baseConfidence}
                finalScore={currentStack.matchScore}
                positiveFactors={explanation.topPositiveFactors}
                negativeFactors={explanation.topNegativeFactors}
                stackTitle={currentStack.title}
              />
            )}
          </div>
        </div>
      )}
    </div>
  );
};
