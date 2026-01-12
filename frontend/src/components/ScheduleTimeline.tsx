import React from 'react';

interface ScheduleItem {
    course_id: string;
    term: string;
    section: number;
}

interface OptimizationResult {
    student_id: string;
    recommended_courses: ScheduleItem[];
    total_credits: number;
    status: string;
}

interface Props {
    result: OptimizationResult;
    onClose: () => void;
}

export const ScheduleTimeline: React.FC<Props> = ({ result, onClose }) => {
    const terms = ["Spring2026", "Summer2026", "Fall2026"];

    return (
        <div className="fixed inset-0 bg-gray-900/60 backdrop-blur-sm flex items-center justify-center z-50 p-4 animate-fade-in">
            <div className="bg-white rounded-xl shadow-2xl w-full max-w-5xl max-h-[90vh] flex flex-col overflow-hidden">
                {/* Header */}
                <div className="px-8 py-6 border-b border-gray-100 flex justify-between items-start bg-gray-50/50">
                    <div>
                        <h3 className="text-2xl font-bold text-gray-900">Recommended Schedule</h3>
                        <p className="text-sm text-gray-500 mt-1">
                            Optimization Status: <span className="font-semibold text-green-600">{result.status}</span>
                            <span className="mx-2">•</span>
                            Total Credits: {result.total_credits}
                        </p>
                    </div>
                    <button
                        onClick={onClose}
                        className="text-gray-400 hover:text-gray-600 p-2 hover:bg-gray-100 rounded-full transition"
                    >
                        ✕
                    </button>
                </div>

                {/* Timeline Content */}
                <div className="p-8 overflow-y-auto bg-gray-50 flex-1">
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                        {terms.map(term => {
                            const courses = result.recommended_courses.filter(c => c.term === term);
                            const isSummer = term.includes("Summer");

                            if (courses.length === 0) return (
                                <div key={term} className="opacity-50 border-2 border-dashed border-gray-200 rounded-xl p-6 flex items-center justify-center min-h-[200px]">
                                    <span className="text-gray-400 font-medium">No courses for {term}</span>
                                </div>
                            );

                            return (
                                <div key={term} className="flex flex-col space-y-4">
                                    <div className="flex items-center justify-between">
                                        <h4 className="text-lg font-bold text-gray-800">{term}</h4>
                                        <span className="text-xs font-mono text-gray-500">{courses.reduce((acc, _c) => acc + 3, 0)} Credits</span>
                                    </div>

                                    <div className={`space-y-3 ${isSummer ? 'opacity-90' : ''}`}>
                                        {courses.map((course, idx) => (
                                            <div
                                                key={idx}
                                                className="bg-white p-4 rounded-lg shadow-sm border border-gray-200 hover:shadow-md transition-shadow group relative overflow-hidden"
                                            >
                                                <div className="absolute left-0 top-0 bottom-0 w-1 bg-csueb-red group-hover:bg-red-700 transition-colors"></div>
                                                <div className="flex justify-between items-start">
                                                    <span className="font-bold text-gray-900 text-lg">{course.course_id}</span>
                                                    <span className="text-[10px] font-bold uppercase tracking-wider text-gray-400 bg-gray-100 px-2 py-0.5 rounded">
                                                        Section {course.section}
                                                    </span>
                                                </div>
                                                <p className="text-xs text-gray-500 mt-1">Core Requirement</p>
                                            </div>
                                        ))}
                                        {/* Placeholder for visual balance */}
                                        {courses.length < 3 && !isSummer && (
                                            <div className="h-24 border-2 border-dashed border-gray-100 rounded-lg flex items-center justify-center">
                                                <span className="text-gray-300 text-xs">Free Slot</span>
                                            </div>
                                        )}
                                    </div>
                                </div>
                            );
                        })}
                    </div>
                </div>

                {/* Footer */}
                <div className="px-8 py-4 bg-white border-t border-gray-100 flex justify-end">
                    <button
                        onClick={onClose}
                        className="px-6 py-2.5 bg-gray-900 text-white rounded-lg text-sm font-medium hover:bg-gray-800 shadow-lg shadow-gray-200 transition-all transform hover:-translate-y-0.5"
                    >
                        Close Schedule
                    </button>
                </div>
            </div>
        </div>
    );
};
