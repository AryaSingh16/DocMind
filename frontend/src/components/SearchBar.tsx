"use client";

import { useState } from "react";
import { queryDocuments } from "@/lib/api";
import AnswerCard from "@/components/AnswerCard";

export default function SearchBar() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [isSearching, setIsSearching] = useState(false);
  const [error, setError] = useState("");
  const [sources, setSources] = useState<{doc_name: string; page: number; text: string;}[]>([]);

  async function handleSearch() {
    if (!question.trim()) return;
    setIsSearching(true);
    setError("");
    setAnswer("");
    setSources([]);

    try {
      const result = await queryDocuments(question);
      setAnswer(result.answer);
      setSources(result.sources);
    } catch (err: any) {
      setError(`Search failed: ${err.message}`);
    } finally {
      setIsSearching(false);
    }
  }

  return (
    <div className="space-y-8">
      <div className="relative group">
        <div className="absolute inset-0 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-xl blur opacity-25 group-hover:opacity-40 transition-opacity duration-300"></div>
        <div className="relative flex items-center bg-neutral-950 border border-neutral-800 rounded-xl overflow-hidden focus-within:border-indigo-500 focus-within:ring-1 focus-within:ring-indigo-500 transition-all shadow-inner">
          <div className="pl-4 pr-2 text-neutral-500">
             <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor" className="w-5 h-5">
              <path strokeLinecap="round" strokeLinejoin="round" d="M21 21l-5.197-5.197m0 0A7.5 7.5 0 105.196 5.196a7.5 7.5 0 0010.607 10.607z" />
            </svg>
          </div>
          <input
            className="flex-1 bg-transparent border-none py-4 px-2 text-neutral-100 placeholder-neutral-600 focus:outline-none focus:ring-0"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask anything about your documents..."
            disabled={isSearching}
            onKeyDown={(e) => e.key === "Enter" && handleSearch()}
          />
          <button
            className="m-2 bg-indigo-600 hover:bg-indigo-500 text-white px-6 py-2 rounded-lg font-medium tracking-wide disabled:opacity-50 disabled:cursor-not-allowed transition-colors shadow-md"
            onClick={handleSearch}
            disabled={isSearching || !question.trim()}
          >
            {isSearching ? (
              <span className="flex items-center gap-2">
                <svg className="animate-spin h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
                Thinking
              </span>
            ) : "Search"}
          </button>
        </div>
      </div>

      {error && (
         <div className="bg-red-500/10 border border-red-500/20 text-red-400 p-4 rounded-xl text-sm animate-in fade-in slide-in-from-top-2">
            {error}
         </div>
      )}

      {answer && <AnswerCard answer={answer} sources={sources} />}
    </div>
  );
}