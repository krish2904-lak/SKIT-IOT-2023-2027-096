import React, { useEffect, useState } from 'react';
import type { RoadmapStep } from '../../types';

interface LearningRoadmapTimelineProps {
  stackId: string;
  stackTitle: string;
  estimatedTimeToLearn: string;
  roadmap: RoadmapStep[];
}

const STORAGE_KEY = 'f096_roadmap_completed_phases';

function loadSavedPhases(): Record<string, boolean> {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    return raw ? (JSON.parse(raw) as Record<string, boolean>) : {};
  } catch {
    return {};
  }
}

export const LearningRoadmapTimeline: React.FC<LearningRoadmapTimelineProps> = ({
  stackId,
  stackTitle,
  estimatedTimeToLearn,
  roadmap,
}) => {
  const [completedPhases, setCompletedPhases] = useState<Record<string, boolean>>(loadSavedPhases);
  const [isCopied, setIsCopied] = useState(false);

  useEffect(() => {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(completedPhases));
    } catch {
      // Ignore storage quota / privacy mode errors
    }
  }, [completedPhases]);

  const togglePhase = (phaseKey: string) => {
    setCompletedPhases((prev) => ({
      ...prev,
      [phaseKey]: !prev[phaseKey],
    }));
  };

  const completedCount = roadmap.filter((step) => completedPhases[`${stackId}-${step.phase}`]).length;
  const progressPercent = roadmap.length ? Math.round((completedCount / roadmap.length) * 100) : 0;

  const handleCopyRoadmap = () => {
    if (!roadmap.length) return;
    const text = roadmap
      .map(
        (r, i) =>
          `${i + 1}. [${r.duration}] ${r.phase}: ${r.title}\n   Topics: ${r.topics.join(', ')}\n   Resource: ${r.recommendedResource}`
      )
      .join('\n\n');
    navigator.clipboard?.writeText(`Learning Roadmap for ${stackTitle}:\n\n${text}`);
    setIsCopied(true);
    setTimeout(() => setIsCopied(false), 2500);
  };

  return (
    <div className="space-y-4 pt-1">
      {/* Header Bar with Progress */}
      <div className="bg-slate-50/90 border border-slate-200/80 rounded-2xl p-4 space-y-3">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <span className="text-[10px] font-bold text-indigo-600 uppercase tracking-widest">
              3-Phase Execution Pathway
            </span>
            <div className="text-xs text-slate-600 mt-0.5">
              <strong className="text-slate-900">{completedCount}</strong> of{' '}
              <strong className="text-slate-900">{roadmap.length}</strong> phases marked complete •
              Target Horizon:{' '}
              <span className="font-mono font-bold text-indigo-700">{estimatedTimeToLearn}</span>
            </div>
          </div>

          <button
            type="button"
            onClick={handleCopyRoadmap}
            className="btn-interactive px-3 py-1.5 bg-white hover:bg-slate-100 text-slate-700 rounded-xl border border-slate-200 text-xs font-semibold transition cursor-pointer flex items-center gap-1.5 shadow-2xs self-start sm:self-auto"
          >
            {isCopied ? (
              <span className="text-emerald-600 font-bold">✓ Roadmap Copied</span>
            ) : (
              <>
                <svg className="w-3.5 h-3.5 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M8 5H6a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2v-1M8 5a2 2 0 002 2h2a2 2 0 002-2M8 5a2 2 0 012-2h2a2 2 0 012 2"
                  />
                </svg>
                <span>Copy Roadmap</span>
              </>
            )}
          </button>
        </div>

        {/* Phase Completion Progress Bar */}
        <div className="flex items-center gap-3">
          <div className="flex-1 h-1.5 bg-slate-200/80 rounded-full overflow-hidden">
            <div
              className="h-1.5 rounded-full bg-gradient-to-r from-indigo-500 to-emerald-500 transition-all duration-500"
              style={{ width: `${progressPercent}%` }}
            />
          </div>
          <span className="text-[11px] font-mono font-bold text-slate-600 shrink-0">
            {progressPercent}% Done
          </span>
        </div>
      </div>

      {/* Timeline Steps */}
      <div className="relative space-y-3.5 pl-4 sm:pl-5 before:content-[''] before:absolute before:left-1.5 sm:before:left-2 before:top-3 before:bottom-3 before:w-0.5 before:bg-indigo-100">
        {roadmap.map((step, idx) => {
          const key = `${stackId}-${step.phase}`;
          const isDone = Boolean(completedPhases[key]);

          return (
            <div key={step.phase} className="relative">
              {/* Timeline Node Dot */}
              <button
                type="button"
                onClick={() => togglePhase(key)}
                title={isDone ? 'Mark phase incomplete' : 'Mark phase complete'}
                className={`absolute -left-[18px] sm:-left-[20px] top-4 w-5 h-5 rounded-full border-2 flex items-center justify-center text-[10px] font-bold transition cursor-pointer ${
                  isDone
                    ? 'bg-emerald-500 border-emerald-500 text-white shadow-xs'
                    : 'bg-white border-indigo-500 text-indigo-700 hover:bg-indigo-50'
                }`}
              >
                {isDone ? '✓' : idx + 1}
              </button>

              <div
                className={`p-4 rounded-2xl border transition-all card-hover-lift space-y-2.5 ${
                  isDone
                    ? 'border-emerald-200 bg-emerald-50/30'
                    : 'border-slate-200/90 bg-white'
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                  <span className={`font-bold ${isDone ? 'text-emerald-700' : 'text-indigo-700'}`}>
                    {step.phase}
                  </span>
                  <div className="flex items-center gap-2">
                    <span className="px-2.5 py-0.5 rounded-full font-mono font-semibold bg-indigo-50 text-indigo-800 border border-indigo-200/70 text-[11px]">
                      {step.duration}
                    </span>
                    <button
                      type="button"
                      onClick={() => togglePhase(key)}
                      className={`px-2 py-0.5 rounded-md text-[11px] font-semibold cursor-pointer transition ${
                        isDone
                          ? 'bg-emerald-100 text-emerald-800'
                          : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                      }`}
                    >
                      {isDone ? 'Completed' : 'Mark Done'}
                    </button>
                  </div>
                </div>

                <h4 className="text-sm font-bold text-slate-900 tracking-tight">{step.title}</h4>

                <div className="flex flex-wrap gap-1.5">
                  {step.topics.map((topic) => (
                    <span
                      key={topic}
                      className="bg-slate-50 border border-slate-200 text-slate-700 px-2.5 py-0.5 rounded-lg text-[11px] font-medium"
                    >
                      • {topic}
                    </span>
                  ))}
                </div>

                <p className="text-[11px] text-slate-600 pt-1 border-t border-slate-100">
                  <strong className="text-slate-800">Recommended Resource:</strong>{' '}
                  {step.recommendedResource}
                </p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
