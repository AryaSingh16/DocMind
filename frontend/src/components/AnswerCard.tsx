"use client";

type Source = {
  doc_name: string;
  page: number;
  text: string;
};

type Props = {
  answer: string;
  sources: Source[];
};

export default function AnswerCard({ answer, sources }: Props) {
  return (
    <div className="mt-8 space-y-6 bg-neutral-900 border border-neutral-800 p-6 sm:p-8 rounded-2xl shadow-xl animate-in fade-in slide-in-from-bottom-4">
      <div className="space-y-4">
        <h2 className="text-sm uppercase tracking-widest font-bold text-indigo-400">Response</h2>
        <div className="text-neutral-200 leading-relaxed text-lg font-light">
          {answer}
        </div>
      </div>

      {sources.length > 0 && (
        <div className="pt-6 border-t border-neutral-800/50">
          <h3 className="text-sm uppercase tracking-widest font-bold text-neutral-500 mb-4">
            Grounded Sources
          </h3>
          <div className="grid gap-3">
            {sources.map((source, index) => (
              <div
                key={index}
                className="bg-neutral-950/50 border border-neutral-800/80 rounded-xl p-4 hover:border-neutral-700 transition-colors"
              >
                <div className="flex items-center gap-2 mb-2">
                  <span className="bg-indigo-500/20 text-indigo-300 text-xs font-semibold px-2.5 py-0.5 rounded flex items-center gap-1">
                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor" className="w-3 h-3">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
                    </svg>
                    {source.doc_name}
                  </span>
                  <span className="text-neutral-500 text-xs font-medium border border-neutral-800 rounded px-1.5 py-0.5">
                    Page {source.page}
                  </span>
                </div>
                <p className="text-sm text-neutral-400 leading-relaxed font-serif italic">
                  "{source.text}"
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}