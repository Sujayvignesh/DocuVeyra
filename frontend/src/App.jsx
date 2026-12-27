
import { useState } from "react";
import { motion } from "framer-motion";
import {
  FileText,
  GitCompareArrows,
  Upload,
  ShieldCheck,
  Sparkles,
  ArrowRight,
  CheckCircle2,
  AlertCircle,
  AlertTriangle,
  ShieldAlert,
  Info,
  TrendingUp,
} from "lucide-react";

function App() {
  const [file1, setFile1] = useState(null);
  const [file2, setFile2] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [downloading, setDownloading] = useState(false);

  // Handle document selection
  const handleFileChange = (event, documentNumber) => {
    const file = event.target.files[0];

    if (!file) return;

    const validFile = /\.(pdf|docx)$/i.test(file.name);

    if (!validFile) {
      setError("Please select a PDF or DOCX file.");
      event.target.value = "";
      return;
    }

    setError("");
    setResult(null);

    if (documentNumber === 1) {
      setFile1(file);
    } else {
      setFile2(file);
    }
  };

  // Compare documents
  const handleCompare = async () => {
    if (!file1 || !file2) {
      setError("Please upload both documents.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    const formData = new FormData();
    formData.append("file1", file1);
    formData.append("file2", file2);

    try {
      const response = await fetch(
`${import.meta.env.VITE_API_URL}/compare`,        {
          method: "POST",
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Document comparison failed."
        );
      }

      setResult(data);
    } catch (err) {
      setError(
        err.message || "Unable to connect to the backend."
      );
    } finally {
      setLoading(false);
    }
  };

  // Download comparison report
  const handleDownloadReport = async () => {
    if (!file1 || !file2 || downloading) return;

    setDownloading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("file1", file1);
      formData.append("file2", file2);

      const response = await fetch(
      `${import.meta.env.VITE_API_URL}/compare/report`,        {
          method: "POST",
          body: formData,
        }
      );

      if (!response.ok) {
        let message = "Report generation failed.";

        try {
          const data = await response.json();
          message = data.detail || message;
        } catch {
          // Keep default error message.
        }

        throw new Error(message);
      }

      const blob = await response.blob();

      if (blob.size === 0) {
        throw new Error("The generated PDF is empty.");
      }

      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");

      link.href = url;
      link.download = "DOCUSCAN_Comparison_Report.pdf";

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.setTimeout(() => {
        window.URL.revokeObjectURL(url);
      }, 1000);

    } catch (err) {
      setError(
        err.message || "Unable to download report."
      );
    } finally {
      setDownloading(false);
    }
  };

  // Get impact analysis safely
  const impactItems = result?.impact_analysis || [];

  const criticalCount = impactItems.filter(
    (item) => item.impact === "Critical"
  ).length;

  const moderateCount = impactItems.filter(
    (item) => item.impact === "Moderate"
  ).length;

  const minorCount = impactItems.filter(
    (item) => item.impact === "Minor"
  ).length;

  // Impact styles
  const getImpactStyle = (impact) => {
    switch (impact) {
      case "Critical":
        return {
          color: "text-red-300",
          border: "border-red-400/30",
          background: "bg-red-400/10",
          icon: ShieldAlert,
        };

      case "Moderate":
        return {
          color: "text-amber-300",
          border: "border-amber-400/30",
          background: "bg-amber-400/10",
          icon: AlertTriangle,
        };

      default:
        return {
          color: "text-emerald-300",
          border: "border-emerald-400/30",
          background: "bg-emerald-400/10",
          icon: Info,
        };
    }
  };

  return (
    <div className="min-h-screen overflow-hidden bg-[#030b0a] text-white">

      {/* Background glow */}
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -left-40 top-20 h-96 w-96 rounded-full bg-emerald-500/10 blur-[120px]" />
        <div className="absolute -right-40 top-60 h-96 w-96 rounded-full bg-cyan-500/10 blur-[120px]" />
        <div className="absolute bottom-0 left-1/3 h-72 w-72 rounded-full bg-emerald-400/10 blur-[120px]" />
      </div>

      {/* Navigation */}
      <nav className="relative z-10 flex items-center justify-between border-b border-emerald-400/10 bg-black/20 px-6 py-5 backdrop-blur-xl md:px-12">
        <div className="flex items-center gap-3">
          <div className="rounded-xl border border-emerald-400/30 bg-emerald-400/10 p-2">
            <FileText className="text-emerald-400" size={25} />
          </div>

          <div>
            <h1 className="text-2xl font-bold tracking-wider">
              DOCU<span className="text-emerald-400">SCAN</span>
            </h1>

            <p className="text-[9px] tracking-[0.35em] text-gray-500">
              DOCUMENT INTELLIGENCE
            </p>
          </div>
        </div>

        <div className="hidden items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/5 px-4 py-2 text-xs text-emerald-300 sm:flex">
          <span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400" />
          SYSTEM ONLINE
        </div>
      </nav>

      <main className="relative z-10 mx-auto max-w-6xl px-6 py-16 md:py-24">

        {/* Hero */}
        <motion.div
          initial={{ opacity: 0, y: 35 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          className="text-center"
        >
          <div className="mb-7 inline-flex items-center gap-2 rounded-full border border-emerald-400/20 bg-emerald-400/5 px-5 py-2 text-xs tracking-widest text-emerald-300">
            <Sparkles size={15} />
            SMART DOCUMENT ANALYSIS
          </div>

          <h2 className="text-4xl font-bold leading-tight md:text-6xl">
            Compare Documents.
            <br />

            <span className="bg-gradient-to-r from-emerald-300 via-cyan-300 to-emerald-400 bg-clip-text text-transparent">
              Discover Every Difference.
            </span>
          </h2>

          <p className="mx-auto mt-7 max-w-2xl text-sm leading-7 text-gray-400 md:text-base">
            Analyze two documents intelligently. Identify changes,
            missing information and similarities through one
            powerful comparison workspace.
          </p>
        </motion.div>

        {/* Upload Cards */}
        <div className="mt-16 grid gap-8 md:grid-cols-2">

          {[1, 2].map((number) => (
            <motion.div
              key={number}
              initial={{ opacity: 0, y: 40 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{
                delay: number * 0.2,
                duration: 0.7,
              }}
              whileHover={{
                y: -8,
                rotateX: 2,
                rotateY: number === 1 ? 1 : -1,
              }}
              style={{ transformStyle: "preserve-3d" }}
              className="group rounded-3xl border border-emerald-400/20 bg-gradient-to-br from-white/[0.09] to-white/[0.02] p-7 shadow-[0_20px_80px_rgba(0,0,0,0.4)] backdrop-blur-2xl transition-all duration-300 hover:border-cyan-300/50 hover:shadow-[0_20px_80px_rgba(16,185,129,0.12)] md:p-9"
            >
              <div className="flex items-center justify-between">
                <div className="rounded-2xl border border-emerald-400/20 bg-emerald-400/10 p-4">
                  <FileText className="text-emerald-300" size={30} />
                </div>

                <span className="rounded-full border border-cyan-400/20 bg-cyan-400/5 px-4 py-2 text-xs text-cyan-300">
                  0{number}
                </span>
              </div>

              <h3 className="mt-7 text-2xl font-semibold">
                Document {number}
              </h3>

              <p className="mt-2 text-sm text-gray-400">
                {number === 1
                  ? "Upload your original document"
                  : "Upload your updated document"}
              </p>

              <label className="mt-8 flex h-48 cursor-pointer flex-col items-center justify-center rounded-2xl border border-dashed border-emerald-400/30 bg-black/20 transition-all duration-300 hover:border-cyan-300/60 hover:bg-emerald-400/[0.04]">

                <input
                  type="file"
                  accept=".pdf,.docx"
                  className="hidden"
                  onChange={(event) =>
                    handleFileChange(event, number)
                  }
                />

                <div className="mb-4 rounded-2xl bg-emerald-400/10 p-4">
                  <Upload size={28} className="text-emerald-300" />
                </div>

                <p className="max-w-full truncate px-4 text-sm font-medium text-gray-200">
                  {number === 1
                    ? file1?.name || "Choose original document"
                    : file2?.name || "Choose updated document"}
                </p>

                <p className="mt-2 text-xs text-gray-500">
                  PDF or DOCX supported
                </p>
              </label>
            </motion.div>
          ))}
        </div>

        {/* Compare Button */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7 }}
          className="mt-12 flex flex-col items-center"
        >
          <motion.button
            whileHover={{ scale: loading ? 1 : 1.05, y: loading ? 0 : -3 }}
            whileTap={{ scale: loading ? 1 : 0.97 }}
            onClick={handleCompare}
            disabled={loading || !file1 || !file2}
            className="flex items-center gap-3 rounded-2xl border border-emerald-300/30 bg-gradient-to-r from-emerald-500 to-cyan-500 px-10 py-5 font-semibold text-[#03100d] shadow-[0_0_40px_rgba(16,185,129,0.2)] transition-all hover:shadow-[0_0_60px_rgba(6,182,212,0.35)] disabled:cursor-not-allowed disabled:opacity-40"
          >
            <GitCompareArrows size={21} />

            {loading
              ? "COMPARING DOCUMENTS..."
              : "COMPARE DOCUMENTS"}

            <ArrowRight size={19} />
          </motion.button>

          <div className="mt-7 flex items-center gap-2 text-xs text-gray-500">
            <ShieldCheck size={15} className="text-emerald-400" />
            Documents are processed by your local backend
          </div>
        </motion.div>

        {/* Error Message */}
        {error && (
          <div className="mx-auto mt-8 flex max-w-2xl items-center gap-3 rounded-xl border border-red-400/30 bg-red-500/10 p-4 text-sm text-red-300">
            <AlertCircle size={20} />
            {error}
          </div>
        )}

        {/* Comparison Results */}
        {result && (
          <motion.section
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="mt-20"
          >
            <div className="mb-10 text-center">
              <div className="mb-4 inline-flex items-center gap-2 text-emerald-300">
                <CheckCircle2 size={20} />
                COMPARISON COMPLETED
              </div>

              <h2 className="text-3xl font-bold">
                Comparison Results
              </h2>

              <p className="mt-3 text-sm text-gray-400">
                {result.document1} vs {result.document2}
              </p>
            </div>

            {/* KPI Cards */}
            <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">

              {[
                {
                  label: "Text Similarity",
                  value: `${result.similarity_percentage}%`,
                  color: "text-emerald-300",
                },
                {
                  label: "Text Difference",
                  value: `${result.difference_percentage}%`,
                  color: "text-cyan-300",
                },
                {
                  label: "Added Sentences",
                  value: result.added_count,
                  color: "text-emerald-300",
                },
                {
                  label: "Removed Sentences",
                  value: result.removed_count,
                  color: "text-red-300",
                },
              ].map((item) => (
                <div
                  key={item.label}
                  className="rounded-2xl border border-emerald-400/20 bg-white/[0.04] p-6 backdrop-blur-xl"
                >
                  <p className="text-sm text-gray-400">
                    {item.label}
                  </p>

                  <h3 className={`mt-3 text-3xl font-bold ${item.color}`}>
                    {item.value}
                  </h3>
                </div>
              ))}
            </div>

            {/* Similarity Progress */}
            <div className="mt-8 rounded-2xl border border-emerald-400/20 bg-white/[0.04] p-7">
              <div className="mb-4 flex justify-between text-sm">
                <span className="text-gray-300">
                  Text Similarity Score
                </span>

                <span className="font-semibold text-emerald-300">
                  {result.similarity_percentage}%
                </span>
              </div>

              <div className="h-3 overflow-hidden rounded-full bg-white/10">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-emerald-400 to-cyan-400 transition-all duration-1000"
                  style={{
                    width: `${result.similarity_percentage}%`,
                  }}
                />
              </div>

              {/* Document Statistics */}
              <div className="mt-8">
                <h3 className="mb-5 text-xl font-semibold text-white">
                  Document Statistics
                </h3>

                <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">

                  {[
                    {
                      label: "Original Word Count",
                      value: result.document1_word_count,
                      color: "text-emerald-300",
                    },
                    {
                      label: "Updated Word Count",
                      value: result.document2_word_count,
                      color: "text-cyan-300",
                    },
                    {
                      label: "Original Sentences",
                      value: result.document1_sentence_count,
                      color: "text-emerald-300",
                    },
                    {
                      label: "Updated Sentences",
                      value: result.document2_sentence_count,
                      color: "text-cyan-300",
                    },
                  ].map((item) => (
                    <div
                      key={item.label}
                      className="rounded-2xl border border-emerald-400/20 bg-white/[0.04] p-6 backdrop-blur-xl"
                    >
                      <p className="text-sm text-gray-400">
                        {item.label}
                      </p>

                      <h3 className={`mt-3 text-3xl font-bold ${item.color}`}>
                        {(item.value ?? 0).toLocaleString()}
                      </h3>
                    </div>
                  ))}

                </div>
              </div>
            </div>

            {/* CHANGE IMPACT ANALYSIS */}
            <div className="mt-10">

              <div className="mb-7">
                <div className="mb-3 flex items-center gap-2 text-cyan-300">
                  <TrendingUp size={20} />
                  <span className="text-xs font-semibold tracking-[0.2em]">
                    DOCUMENT INTELLIGENCE
                  </span>
                </div>

                <h3 className="text-2xl font-bold">
                  Change Impact Analysis
                </h3>

                <p className="mt-2 text-sm text-gray-400">
                  Classification of detected modifications based on
                  their potential importance.
                </p>
              </div>

              {/* Impact Summary Cards */}
              <div className="grid gap-5 sm:grid-cols-3">

                {[
                  {
                    label: "Critical Changes",
                    value: criticalCount,
                    priority: "HIGH PRIORITY",
                    icon: ShieldAlert,
                    color: "text-red-300",
                    border: "border-red-400/30",
                    background: "bg-red-400/10",
                  },
                  {
                    label: "Moderate Changes",
                    value: moderateCount,
                    priority: "MEDIUM PRIORITY",
                    icon: AlertTriangle,
                    color: "text-amber-300",
                    border: "border-amber-400/30",
                    background: "bg-amber-400/10",
                  },
                  {
                    label: "Minor Changes",
                    value: minorCount,
                    priority: "LOW PRIORITY",
                    icon: Info,
                    color: "text-emerald-300",
                    border: "border-emerald-400/30",
                    background: "bg-emerald-400/10",
                  },
                ].map((item) => {
                  const Icon = item.icon;

                  return (
                    <motion.div
                      key={item.label}
                      whileHover={{ y: -5 }}
                      className={`rounded-2xl border ${item.border} ${item.background} p-6 backdrop-blur-xl`}
                    >
                      <div className="flex items-center justify-between">
                        <p className="text-sm text-gray-300">
                          {item.label}
                        </p>

                        <Icon className={item.color} size={23} />
                      </div>

                      <h4 className={`mt-5 text-4xl font-bold ${item.color}`}>
                        {item.value}
                      </h4>

                      <p className={`mt-2 text-[10px] font-semibold tracking-widest ${item.color}`}>
                        {item.priority}
                      </p>
                    </motion.div>
                  );
                })}

              </div>

              {/* Impact Details */}
              <div className="mt-7 space-y-5">

                {impactItems.length > 0 ? (
                  impactItems.map((item, index) => {
                    const style = getImpactStyle(item.impact);
                    const Icon = style.icon;

                    return (
                      <motion.div
                        key={index}
                        initial={{ opacity: 0, y: 15 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: index * 0.08 }}
                        className={`rounded-2xl border ${style.border} bg-white/[0.04] p-6 backdrop-blur-xl`}
                      >

                        {/* Change Header */}
                        <div className="mb-5 flex flex-wrap items-center justify-between gap-3">

                          <div className="flex items-center gap-3">
                            <div className={`rounded-xl ${style.background} p-3`}>
                              <Icon className={style.color} size={22} />
                            </div>

                            <div>
                              <h4 className="font-semibold text-white">
                                Change #{index + 1}
                              </h4>

                              <p className="text-xs text-gray-500">
                                {item.type || "Modified"}
                              </p>
                            </div>
                          </div>

                          <div className="flex flex-wrap gap-2">
                            <span className={`rounded-full border ${style.border} ${style.background} px-4 py-2 text-xs font-semibold ${style.color}`}>
                              {item.impact || "Minor"}
                            </span>

                            <span className="rounded-full border border-white/10 bg-white/5 px-4 py-2 text-xs text-gray-300">
                              {item.priority || "Low"} Priority
                            </span>
                          </div>

                        </div>

                        {/* Reason */}
                        <div className="mb-5 rounded-xl border border-white/10 bg-black/20 p-4">
                          <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-gray-400">
                            Analysis Reason
                          </p>

                          <p className="text-sm leading-6 text-gray-300">
                            {item.reason || "No explanation available."}
                          </p>
                        </div>

                        {/* Original and Updated Content */}
                        <div className="grid gap-4 md:grid-cols-2">

                          <div className="rounded-xl border border-red-400/20 bg-red-400/5 p-4">
                            <p className="mb-3 text-xs font-bold tracking-wider text-red-300">
                              ORIGINAL CONTENT
                            </p>

                            {(item.old || []).length > 0 ? (
                              item.old.map((sentence, i) => (
                                <p
                                  key={i}
                                  className="mb-2 text-sm leading-6 text-red-100 last:mb-0"
                                >
                                  {sentence}
                                </p>
                              ))
                            ) : (
                              <p className="text-sm text-gray-500">
                                No original content.
                              </p>
                            )}
                          </div>

                          <div className="rounded-xl border border-emerald-400/20 bg-emerald-400/5 p-4">
                            <p className="mb-3 text-xs font-bold tracking-wider text-emerald-300">
                              UPDATED CONTENT
                            </p>

                            {(item.new || []).length > 0 ? (
                              item.new.map((sentence, i) => (
                                <p
                                  key={i}
                                  className="mb-2 text-sm leading-6 text-emerald-100 last:mb-0"
                                >
                                  {sentence}
                                </p>
                              ))
                            ) : (
                              <p className="text-sm text-gray-500">
                                No updated content.
                              </p>
                            )}
                          </div>

                        </div>
                      </motion.div>
                    );
                  })
                ) : (
                  <div className="rounded-2xl border border-white/10 bg-white/[0.04] p-8 text-center">
                    <CheckCircle2
                      size={32}
                      className="mx-auto mb-3 text-emerald-300"
                    />

                    <p className="font-semibold text-white">
                      No impact details available
                    </p>

                    <p className="mt-2 text-sm text-gray-500">
                      The backend did not return any classified changes.
                    </p>
                  </div>
                )}

              </div>
            </div>

            {/* Added and Removed Sentences */}
            <div className="mt-10 grid gap-6 md:grid-cols-2">

              {/* Added Sentences */}
              <div className="rounded-2xl border border-emerald-400/20 bg-white/[0.04] p-6">
                <h3 className="mb-5 text-lg font-semibold text-emerald-300">
                  Added Sentences ({result.added_count})
                </h3>

                <div className="max-h-96 space-y-3 overflow-y-auto">
                  {result.added_lines?.length > 0 ? (
                    result.added_lines.map((sentence, index) => (
                      <div
                        key={index}
                        className="rounded-xl border border-emerald-400/20 bg-emerald-400/10 p-4 text-sm leading-6 text-emerald-100"
                      >
                        {sentence}
                      </div>
                    ))
                  ) : (
                    <p className="text-sm text-gray-500">
                      No added sentences.
                    </p>
                  )}
                </div>
              </div>

              {/* Removed Sentences */}
              <div className="rounded-2xl border border-red-400/20 bg-white/[0.04] p-6">
                <h3 className="mb-5 text-lg font-semibold text-red-300">
                  Removed Sentences ({result.removed_count})
                </h3>

                <div className="max-h-96 space-y-3 overflow-y-auto">
                  {result.removed_lines?.length > 0 ? (
                    result.removed_lines.map((sentence, index) => (
                      <div
                        key={index}
                        className="rounded-xl border border-red-400/20 bg-red-400/10 p-4 text-sm leading-6 text-red-100"
                      >
                        {sentence}
                      </div>
                    ))
                  ) : (
                    <p className="text-sm text-gray-500">
                      No removed sentences.
                    </p>
                  )}
                </div>
              </div>

            </div>

            {/* Modified Sentences */}
            <div className="mt-8 rounded-2xl border border-cyan-400/20 bg-white/[0.04] p-6">

              <h3 className="mb-5 text-lg font-semibold text-cyan-300">
                Modified Sentences ({result.modified_sentences?.length || 0})
              </h3>

              <div className="max-h-96 space-y-5 overflow-y-auto">

                {result.modified_sentences?.length > 0 ? (
                  result.modified_sentences.map((item, index) => (
                    <div
                      key={index}
                      className="grid gap-3 md:grid-cols-2"
                    >
                      <div className="rounded-xl border border-red-400/20 bg-red-400/10 p-4">
                        <p className="mb-2 text-xs font-semibold text-red-300">
                          ORIGINAL
                        </p>

                        {item.old.map((sentence, i) => (
                          <p key={i} className="text-sm leading-6 text-red-100">
                            {sentence}
                          </p>
                        ))}
                      </div>

                      <div className="rounded-xl border border-emerald-400/20 bg-emerald-400/10 p-4">
                        <p className="mb-2 text-xs font-semibold text-emerald-300">
                          UPDATED
                        </p>

                        {item.new.map((sentence, i) => (
                          <p key={i} className="text-sm leading-6 text-emerald-100">
                            {sentence}
                          </p>
                        ))}
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="text-sm text-gray-500">
                    No modified sentences detected.
                  </p>
                )}

              </div>
            </div>

            {/* Download PDF Report */}
            <div className="mt-10 flex justify-center">
              <motion.button
                whileHover={{
                  scale: downloading ? 1 : 1.05,
                  y: downloading ? 0 : -3,
                }}
                whileTap={{ scale: downloading ? 1 : 0.97 }}
                onClick={handleDownloadReport}
                disabled={downloading}
                className="flex items-center gap-3 rounded-xl border border-cyan-400/30 bg-gradient-to-r from-emerald-500 to-cyan-500 px-8 py-4 font-semibold text-[#03100d] shadow-lg transition-all hover:shadow-emerald-500/20 disabled:cursor-not-allowed disabled:opacity-50"
              >
                <FileText size={20} />
                {downloading
                  ? "GENERATING REPORT..."
                  : "DOWNLOAD PDF REPORT"}
              </motion.button>
            </div>

          </motion.section>
        )}

        {/* Footer */}
        <footer className="mt-24 border-t border-white/10 pt-7 text-center text-xs text-gray-600">
          DOCUSCAN © 2026 · DOCUMENT INTELLIGENCE PLATFORM
        </footer>

      </main>
    </div>
  );
}

export default App;
