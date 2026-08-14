"use client";

import { useState, useCallback, useRef } from "react";

// PII category display config
const PII_CATEGORIES: Record<string, { label: string; icon: string; color: string }> = {
  PERSON: { label: "Full Names", icon: "👤", color: "#818cf8" },
  EMAIL_ADDRESS: { label: "Emails", icon: "📧", color: "#34d399" },
  PHONE_NUMBER: { label: "Phones", icon: "📱", color: "#fbbf24" },
  COMPANY_NAME: { label: "Companies", icon: "🏢", color: "#f472b6" },
  ADDRESS: { label: "Addresses", icon: "📍", color: "#fb923c" },
  US_SSN: { label: "SSNs", icon: "🔐", color: "#f87171" },
  CREDIT_CARD: { label: "Credit Cards", icon: "💳", color: "#a78bfa" },
  DATE_OF_BIRTH: { label: "DOBs", icon: "🎂", color: "#38bdf8" },
  IP_ADDRESS: { label: "IP Addresses", icon: "🌐", color: "#4ade80" },
  IN_PAN: { label: "PAN Numbers", icon: "🪪", color: "#e879f9" },
  IN_AADHAAR: { label: "Aadhaar", icon: "🆔", color: "#22d3ee" },
  IN_DIN: { label: "Director IDs", icon: "🎯", color: "#fb7185" },
};

type Stats = Record<string, number>;

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [stats, setStats] = useState<Stats | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [downloadUrl, setDownloadUrl] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5000";

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile?.type === "application/pdf") {
      setFile(droppedFile);
      setError(null);
      setStats(null);
      setDownloadUrl(null);
    } else {
      setError("Please upload a PDF file.");
    }
  }, []);

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      setFile(selectedFile);
      setError(null);
      setStats(null);
      setDownloadUrl(null);
    }
  }, []);

  const handleRedact = useCallback(async () => {
    if (!file) return;

    setIsProcessing(true);
    setProgress(0);
    setError(null);
    setStats(null);
    setDownloadUrl(null);

    // Simulate progress
    const progressInterval = setInterval(() => {
      setProgress((prev) => {
        if (prev >= 90) return prev;
        return prev + Math.random() * 15;
      });
    }, 1000);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API_URL}/api/redact`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.error || "Redaction failed");
      }

      // Get the blob for download
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      setDownloadUrl(url);
      setProgress(100);

      // Fetch stats
      const statsResponse = await fetch(`${API_URL}/api/stats`);
      if (statsResponse.ok) {
        const statsData = await statsResponse.json();
        setStats(statsData.stats);
      }
    } catch (err: unknown) {
      const errorMessage = err instanceof Error ? err.message : "An error occurred during redaction.";
      setError(errorMessage);
    } finally {
      clearInterval(progressInterval);
      setIsProcessing(false);
    }
  }, [file, API_URL]);

  const totalPII = stats ? Object.values(stats).reduce((a, b) => a + b, 0) : 0;

  return (
    <div className="min-h-screen bg-[#0a0a0f] text-white overflow-hidden relative">
      {/* Animated Background Gradient */}
      <div className="fixed inset-0 z-0">
        <div className="absolute top-[-50%] left-[-50%] w-[200%] h-[200%] bg-[radial-gradient(ellipse_at_20%_50%,rgba(88,28,135,0.15),transparent_60%),radial-gradient(ellipse_at_80%_20%,rgba(30,58,138,0.12),transparent_50%),radial-gradient(ellipse_at_50%_80%,rgba(15,118,110,0.08),transparent_60%)]" />
        <div className="absolute inset-0 bg-[url('data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+PGRlZnM+PHBhdHRlcm4gaWQ9ImdyaWQiIHdpZHRoPSI2MCIgaGVpZ2h0PSI2MCIgcGF0dGVyblVuaXRzPSJ1c2VyU3BhY2VPblVzZSI+PHBhdGggZD0iTSA2MCAwIEwgMCAwIDAgNjAiIGZpbGw9Im5vbmUiIHN0cm9rZT0icmdiYSgyNTUsMjU1LDI1NSwwLjAzKSIgc3Ryb2tlLXdpZHRoPSIxIi8+PC9wYXR0ZXJuPjwvZGVmcz48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSJ1cmwoI2dyaWQpIi8+PC9zdmc+')] opacity-40" />
      </div>

      {/* Header */}
      <header className="relative z-10 border-b border-white/5 backdrop-blur-xl bg-white/[0.02]">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-violet-500 to-fuchsia-500 flex items-center justify-center shadow-lg shadow-violet-500/20">
              <span className="text-lg">🛡️</span>
            </div>
            <div>
              <h1 className="text-lg font-semibold tracking-tight">PII Redaction Tool</h1>
              <p className="text-xs text-white/40">Enterprise Data Security</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-400 text-xs font-medium border border-emerald-500/20">
              ● Local Processing
            </span>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="relative z-10 max-w-7xl mx-auto px-6 py-12">
        {/* Hero Section */}
        <div className="text-center mb-12">
          <h2 className="text-4xl md:text-5xl font-bold tracking-tight mb-4">
            <span className="bg-gradient-to-r from-violet-400 via-fuchsia-400 to-pink-400 bg-clip-text text-transparent">
              Intelligent PII Redaction
            </span>
          </h2>
          <p className="text-white/50 text-lg max-w-2xl mx-auto">
            Upload your PDF document and our AI-powered engine will detect and replace
            12 categories of personally identifiable information with consistent fake alternatives.
          </p>
        </div>

        <div className="grid lg:grid-cols-5 gap-8">
          {/* Upload Panel */}
          <div className="lg:col-span-3">
            <div className="rounded-2xl border border-white/10 bg-white/[0.03] backdrop-blur-xl p-8 shadow-2xl shadow-black/20">
              {/* Drop Zone */}
              <div
                className={`relative rounded-xl border-2 border-dashed transition-all duration-300 p-12 text-center cursor-pointer group ${
                  isDragging
                    ? "border-violet-400 bg-violet-500/10 scale-[1.02]"
                    : file
                    ? "border-emerald-500/50 bg-emerald-500/5"
                    : "border-white/10 hover:border-white/20 hover:bg-white/[0.02]"
                }`}
                onDragOver={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
              >
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf"
                  className="hidden"
                  onChange={handleFileSelect}
                />

                {file ? (
                  <div className="space-y-3">
                    <div className="w-16 h-16 mx-auto rounded-2xl bg-emerald-500/10 flex items-center justify-center">
                      <span className="text-3xl">📄</span>
                    </div>
                    <p className="text-white font-medium">{file.name}</p>
                    <p className="text-white/40 text-sm">
                      {(file.size / (1024 * 1024)).toFixed(2)} MB
                    </p>
                    <p className="text-violet-400 text-xs">Click to change file</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <div className="w-20 h-20 mx-auto rounded-2xl bg-white/5 flex items-center justify-center group-hover:bg-white/10 transition-colors">
                      <span className="text-4xl opacity-50 group-hover:opacity-80 transition-opacity">
                        📤
                      </span>
                    </div>
                    <div>
                      <p className="text-white/70 font-medium">
                        Drop your PDF here or click to browse
                      </p>
                      <p className="text-white/30 text-sm mt-1">
                        Supports PDF files up to 50MB
                      </p>
                    </div>
                  </div>
                )}
              </div>

              {/* Redact Button */}
              <button
                onClick={handleRedact}
                disabled={!file || isProcessing}
                className={`w-full mt-6 py-4 rounded-xl font-semibold text-sm tracking-wide transition-all duration-300 ${
                  !file || isProcessing
                    ? "bg-white/5 text-white/20 cursor-not-allowed"
                    : "bg-gradient-to-r from-violet-600 to-fuchsia-600 hover:from-violet-500 hover:to-fuchsia-500 text-white shadow-lg shadow-violet-500/25 hover:shadow-violet-500/40 hover:scale-[1.01] active:scale-[0.99]"
                }`}
              >
                {isProcessing ? (
                  <span className="flex items-center justify-center gap-2">
                    <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                    </svg>
                    Processing...
                  </span>
                ) : (
                  "🛡️ Redact PII"
                )}
              </button>

              {/* Progress Bar */}
              {isProcessing && (
                <div className="mt-4 space-y-2">
                  <div className="h-2 rounded-full bg-white/5 overflow-hidden">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-violet-500 to-fuchsia-500 transition-all duration-500 ease-out"
                      style={{ width: `${progress}%` }}
                    />
                  </div>
                  <p className="text-white/30 text-xs text-center">
                    {progress < 30 ? "Extracting text from PDF..." :
                     progress < 60 ? "Detecting PII entities..." :
                     progress < 90 ? "Generating fake replacements..." :
                     "Finalizing document..."}
                  </p>
                </div>
              )}

              {/* Error */}
              {error && (
                <div className="mt-4 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
                  ⚠️ {error}
                </div>
              )}

              {/* Download */}
              {downloadUrl && (
                <div className="mt-4 p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <span className="text-2xl">✅</span>
                      <div>
                        <p className="text-emerald-400 font-medium">Redaction Complete!</p>
                        <p className="text-emerald-400/60 text-xs">
                          {totalPII} PII instances redacted
                        </p>
                      </div>
                    </div>
                    <a
                      href={downloadUrl}
                      download={`${file?.name?.replace(".pdf", "")}_redacted.docx`}
                      className="px-5 py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-medium transition-colors shadow-lg shadow-emerald-500/20"
                    >
                      ⬇ Download DOCX
                    </a>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Stats Panel */}
          <div className="lg:col-span-2">
            <div className="rounded-2xl border border-white/10 bg-white/[0.03] backdrop-blur-xl p-6 shadow-2xl shadow-black/20 h-full">
              <h3 className="text-sm font-semibold text-white/60 uppercase tracking-wider mb-4">
                Detection Dashboard
              </h3>

              {stats ? (
                <div className="space-y-3">
                  {/* Total Count */}
                  <div className="p-4 rounded-xl bg-gradient-to-r from-violet-500/10 to-fuchsia-500/10 border border-violet-500/20 mb-4">
                    <p className="text-white/40 text-xs uppercase tracking-wider">Total PII Found</p>
                    <p className="text-3xl font-bold bg-gradient-to-r from-violet-400 to-fuchsia-400 bg-clip-text text-transparent">
                      {totalPII}
                    </p>
                  </div>

                  {/* Per-category stats */}
                  <div className="space-y-2 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
                    {Object.entries(stats)
                      .sort(([, a], [, b]) => b - a)
                      .map(([type, count]) => {
                        const config = PII_CATEGORIES[type] || {
                          label: type,
                          icon: "🔒",
                          color: "#94a3b8",
                        };
                        const percentage = totalPII > 0 ? (count / totalPII) * 100 : 0;

                        return (
                          <div
                            key={type}
                            className="flex items-center gap-3 p-3 rounded-lg bg-white/[0.02] hover:bg-white/[0.04] transition-colors group"
                          >
                            <span className="text-lg w-8 text-center">{config.icon}</span>
                            <div className="flex-1 min-w-0">
                              <div className="flex items-center justify-between mb-1">
                                <span className="text-xs text-white/60 truncate">
                                  {config.label}
                                </span>
                                <span
                                  className="text-xs font-bold tabular-nums"
                                  style={{ color: config.color }}
                                >
                                  {count}
                                </span>
                              </div>
                              <div className="h-1 rounded-full bg-white/5 overflow-hidden">
                                <div
                                  className="h-full rounded-full transition-all duration-700 ease-out"
                                  style={{
                                    width: `${percentage}%`,
                                    backgroundColor: config.color,
                                  }}
                                />
                              </div>
                            </div>
                          </div>
                        );
                      })}
                  </div>
                </div>
              ) : (
                <div className="flex flex-col items-center justify-center h-[300px] text-white/20">
                  <span className="text-5xl mb-4 opacity-30">📊</span>
                  <p className="text-sm">Upload a document to see detection stats</p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Features Grid */}
        <div className="mt-16 grid md:grid-cols-3 gap-6">
          {[
            {
              icon: "🔒",
              title: "Fully Local",
              desc: "No data leaves your machine. All processing happens locally using spaCy NER and custom regex engines.",
            },
            {
              icon: "🎭",
              title: "Consistent Personas",
              desc: "Same person → same fake identity everywhere. Name-email correlation preserved for realistic output.",
            },
            {
              icon: "🇮🇳",
              title: "India-Optimized",
              desc: "Custom recognizers for Indian phone numbers, PAN, Aadhaar, DIN, and PIN-code based addresses.",
            },
          ].map((feature) => (
            <div
              key={feature.title}
              className="p-6 rounded-xl border border-white/5 bg-white/[0.02] hover:bg-white/[0.04] transition-all duration-300 group hover:border-white/10"
            >
              <span className="text-3xl mb-4 block group-hover:scale-110 transition-transform">
                {feature.icon}
              </span>
              <h3 className="font-semibold text-white/90 mb-2">{feature.title}</h3>
              <p className="text-white/40 text-sm leading-relaxed">{feature.desc}</p>
            </div>
          ))}
        </div>

        {/* Footer */}
        <footer className="mt-20 text-center text-white/20 text-xs pb-8">
          <p>PII Redaction Tool — Scaler AI Labs Enterprise Data Assignment</p>
          <p className="mt-1">Built with Presidio · spaCy · Next.js · Flask</p>
        </footer>
      </main>
    </div>
  );
}
