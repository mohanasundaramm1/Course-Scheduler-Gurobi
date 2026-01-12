import { useState, useEffect } from 'react'
import axios from 'axios'
import { useAuth } from './context/AuthContext'
import { LoginPage } from './pages/LoginPage'
import RoadToGraduation from './components/RoadToGraduation'
import { Navbar } from './components/Navbar'
import { ScheduleTimeline } from './components/ScheduleTimeline'

// Define interfaces for data
interface Enrollment {
  course_id: string;
  status: string;
  grade: string;
}

interface Student {
  id: string;
  name: string;
  program_id: string;
  start_term: string;
  enrollments?: Enrollment[];
}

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

function App() {
  const { token } = useAuth();

  // AUTH GUARD
  if (!token) {
    return <LoginPage />;
  }

  const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

  // App State
  const [students, setStudents] = useState<Student[]>([])
  const [loading, setLoading] = useState<boolean>(true)
  const [error, setError] = useState<string | null>(null)

  // Optimization State
  const [optimizing, setOptimizing] = useState<boolean>(false)
  const [optResult, setOptResult] = useState<OptimizationResult | null>(null)

  // Configuration Dialog State
  const [configOpen, setConfigOpen] = useState(false);
  const [selectedStudent, setSelectedStudent] = useState<string | null>(null);
  const [targetTerm, setTargetTerm] = useState("Spring2026");
  const [maxCredits, setMaxCredits] = useState<number>(15);
  const [includeSummer, setIncludeSummer] = useState<boolean>(true);
  const [optimizationMode, setOptimizationMode] = useState<string>("standard");

  // Fetch Data on Mount (protected)
  useEffect(() => {
    axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    setLoading(true);
    axios.get(`${API_URL}/students`)
      .then(response => {
        setStudents(response.data)
        setLoading(false)
      })
      .catch((err) => {
        console.error("Error fetching students:", err)
        setLoading(false) // Ensure loading stops regardless of error type
        if (err.response && (err.response.status === 401 || err.response.status === 403)) {
          // Token expired or invalid
          localStorage.removeItem('token');
          localStorage.removeItem('user');
          window.location.href = "/login"; // Force redirect
          return;
        }
        setError("Failed to connect to backend API")
      })
  }, [token, API_URL])

  // Handlers
  const handleOpenConfig = (studentId: string) => {
    setSelectedStudent(studentId);
    setConfigOpen(true);
    // Defaults
    setTargetTerm("Spring2026");
    setMaxCredits(15);
    setIncludeSummer(true);
    setOptimizationMode("standard");
  };

  const handleRunOptimization = async () => {
    if (!selectedStudent) return;

    setOptimizing(true);
    setConfigOpen(false);

    try {
      const response = await axios.post(`${API_URL}/optimize/${selectedStudent}`, {
        max_credits: maxCredits,
        target_term: targetTerm,
        include_summer: includeSummer,
        mode: optimizationMode
      });
      setOptResult(response.data);
    } catch (err: any) {
      alert("Optimization failed: " + (err.response?.data?.detail || err.message));
      console.error(err);
    } finally {
      setOptimizing(false);
    }
  }

  const handleCloseResults = () => {
    setOptResult(null)
    setSelectedStudent(null)
  }

  return (
    <div className="min-h-screen bg-white font-sans text-csueb-black">
      <Navbar />

      <main className="bg-white min-h-screen">
        {/* Banner / Hero Section */}
        <div className="bg-gray-50 border-b border-gray-100 py-16">
          <div className="max-w-7xl mx-auto px-4 sm:px-8 text-center sm:text-left animate-fade-in-up">
            <span className="text-csueb-red font-bold tracking-widest uppercase text-sm mb-2 block">Advisor Portal</span>
            <h1 className="text-4xl sm:text-5xl font-extrabold text-black tracking-tight mb-4">
              Get Ready to <span className="text-csueb-red">Schedule</span>
            </h1>
            <p className="text-lg text-gray-600 max-w-2xl leading-relaxed">
              Review student progress, optimize course loads, and generate graduation paths for the Master of Science in Business Analytics program.
            </p>
          </div>
        </div>

        <div className="max-w-7xl mx-auto px-4 sm:px-8 py-12">
          <div className="flex justify-between items-center mb-8 border-b border-gray-100 pb-4">
            <div>
              <h2 className="text-2xl font-bold text-black">Student Roster</h2>
              <p className="text-sm text-gray-500 mt-1">Select a student to begin optimization.</p>
            </div>
            <div className="flex items-center space-x-2 bg-gray-100 px-3 py-1.5 rounded-full">
              <span className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
              <span className="text-xs font-bold text-gray-700 uppercase tracking-wide">{students.length} Active</span>
            </div>
          </div>

          {loading && (
            <div className="flex flex-col items-center justify-center py-20 space-y-4">
              <div className="w-12 h-12 border-4 border-gray-200 border-t-csueb-red rounded-full animate-spin"></div>
              <span className="text-gray-400 text-sm font-medium tracking-widest">LOADING ROSTER...</span>
            </div>
          )}

          {error && (
            <div className="bg-red-50 border-l-4 border-csueb-red p-6 mb-8 rounded shadow-sm">
              <div className="flex">
                <div className="flex-shrink-0 text-csueb-red">⚠️</div>
                <div className="ml-4">
                  <h3 className="text-lg font-bold text-red-800">Connection Error</h3>
                  <p className="text-red-700 mt-1">{error}</p>
                </div>
              </div>
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {students.map((student, idx) => (
              <div
                key={student.id}
                className="group bg-white rounded-none border border-gray-200 p-6 hover:border-csueb-red transition-all duration-300 hover:shadow-xl relative overflow-hidden flex flex-col"
                style={{ animationDelay: `${idx * 100}ms` }}
              >
                <div className="absolute top-0 left-0 w-full h-1 bg-gray-100 group-hover:bg-csueb-red transition-colors duration-300"></div>

                <div className="flex justify-between items-start mb-6">
                  <div>
                    <h3 className="text-xl font-extrabold text-black group-hover:text-csueb-red transition-colors">{student.name}</h3>
                    <p className="text-sm text-gray-500 font-mono mt-1">{student.id}</p>
                  </div>
                  <span className="bg-gray-100 text-black text-[10px] font-bold px-2 py-1 uppercase tracking-widest">
                    {student.program_id}
                  </span>
                </div>

                <div className="flex-grow space-y-6">
                  <RoadToGraduation studentId={student.id} />

                  <div>
                    <p className="text-[10px] font-bold text-gray-400 uppercase tracking-widest mb-3">Recent Progress</p>
                    <div className="flex flex-wrap gap-2">
                      {student.enrollments && student.enrollments.filter((e: Enrollment) => e.status === 'completed').length > 0 ? (
                        student.enrollments.filter((e: Enrollment) => e.status === 'completed').slice(0, 3).map((e: Enrollment, i: number) => (
                          <span key={i} className="px-2 py-1 bg-gray-50 text-gray-600 text-[10px] font-bold border border-gray-200 uppercase">
                            {e.course_id}
                          </span>
                        ))
                      ) : (
                        <span className="text-gray-300 text-xs italic">No courses completed</span>
                      )}
                      {student.enrollments && student.enrollments.filter((e: Enrollment) => e.status === 'completed').length > 3 && (
                        <span className="px-2 py-1 text-gray-400 text-[10px] font-bold">+{(student.enrollments.filter(e => e.status === 'completed').length - 3)} more</span>
                      )}
                    </div>
                  </div>
                </div>

                <div className="mt-8 pt-6 border-t border-gray-100">
                  <button
                    onClick={() => handleOpenConfig(student.id)}
                    disabled={optimizing}
                    className="w-full group-hover:bg-csueb-red group-hover:text-white bg-black text-white py-3 px-4 text-sm font-bold uppercase tracking-widest transition-all duration-300 flex justify-center items-center space-x-2"
                  >
                    <span>{optimizing && selectedStudent === student.id ? "Processing..." : "Generate Schedule"}</span>
                    {!optimizing && <span className="group-hover:translate-x-1 transition-transform">→</span>}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </main>

      {/* Configuration Modal */}
      {configOpen && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 p-4 transition-all duration-300">
          <div className="bg-white rounded-none shadow-2xl w-full max-w-md overflow-hidden transform transition-all scale-100 border-t-4 border-csueb-red">
            <div className="px-8 py-6 border-b border-gray-100 bg-white">
              <h3 className="text-2xl font-extrabold text-black tracking-tight">Configuration</h3>
              <p className="text-xs text-gray-500 mt-2 uppercase tracking-widest">Optimizing for <span className="text-csueb-red font-bold">{selectedStudent}</span></p>
            </div>

            <div className="p-8 space-y-6">
              <div>
                <label className="block text-xs font-bold uppercase tracking-widest text-gray-500 mb-2">Start Term</label>
                <select
                  value={targetTerm}
                  onChange={(e) => setTargetTerm(e.target.value)}
                  className="w-full border-2 border-gray-200 bg-gray-50 rounded-none focus:border-black focus:ring-0 p-3 text-sm font-bold transition-all appearance-none"
                >
                  <option value="Spring2026">Spring 2026</option>
                  <option value="Summer2026">Summer 2026</option>
                  <option value="Fall2026">Fall 2026</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-bold uppercase tracking-widest text-gray-500 mb-2">Max Credits</label>
                <div className="flex items-center space-x-4">
                  <input
                    type="range"
                    min="3" max="21" step="3"
                    value={maxCredits}
                    onChange={(e) => setMaxCredits(Number(e.target.value))}
                    className="w-full h-1 bg-gray-200 appearance-none cursor-pointer accent-black"
                  />
                  <span className="font-extrabold text-2xl text-black w-12 text-center">{maxCredits}</span>
                </div>
              </div>

              <div>
                <label className="block text-xs font-bold uppercase tracking-widest text-gray-500 mb-2">Optimization Mode</label>
                <select
                  value={optimizationMode}
                  onChange={(e) => setOptimizationMode(e.target.value)}
                  className="w-full border-2 border-gray-200 bg-gray-50 rounded-none focus:border-black focus:ring-0 p-3 text-sm font-bold transition-all appearance-none"
                >
                  <option value="standard">Standard - Balanced Priority</option>
                  <option value="balanced">Balanced Load - Even Distribution</option>
                  <option value="fast">Fast Track - Graduate ASAP</option>
                </select>
                <p className="text-xs text-gray-500 mt-2">
                  {optimizationMode === "standard" && "Prioritizes core courses with moderate pacing"}
                  {optimizationMode === "balanced" && "Distributes credits evenly across terms"}
                  {optimizationMode === "fast" && "Maximizes courses in early terms for quick graduation"}
                </p>
              </div>

              <div className="flex items-center p-4 bg-gray-50 border border-gray-200">
                <input
                  id="summer-check"
                  type="checkbox"
                  checked={includeSummer}
                  onChange={(e) => setIncludeSummer(e.target.checked)}
                  className="h-5 w-5 text-black focus:ring-black border-gray-300 rounded-none cursor-pointer"
                />
                <label htmlFor="summer-check" className="ml-4 block text-sm font-bold text-gray-900 cursor-pointer uppercase tracking-wide">Include Summer?</label>
              </div>
            </div>

            <div className="px-8 py-6 bg-gray-50 flex justify-end space-x-4 border-t border-gray-100">
              <button
                onClick={() => setConfigOpen(false)}
                className="px-6 py-3 border border-gray-300 text-xs font-bold uppercase tracking-widest text-gray-600 hover:bg-white hover:text-black transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleRunOptimization}
                className="px-8 py-3 bg-csueb-red text-white text-xs font-bold uppercase tracking-widest hover:bg-red-700 transition-all flex items-center shadow-lg hover:shadow-xl transform hover:-translate-y-1"
              >
                Run Optimizer
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Results Modal */}
      {optResult && (
        <ScheduleTimeline result={optResult} onClose={handleCloseResults} />
      )}

    </div>
  )
}

export default App
