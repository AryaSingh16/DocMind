import UploadZone from "@/components/UploadZone";
import SearchBar from "@/components/SearchBar";

export default function Home() {
  return (
    <div className="min-h-screen bg-neutral-950 text-white font-sans selection:bg-indigo-500 selection:text-white">
      <div className="max-w-4xl mx-auto px-6 py-20 flex flex-col gap-12">
        <header className="text-center space-y-4">
          <h1 className="text-5xl font-extrabold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 drop-shadow-sm">
            DocMind
          </h1>
          <p className="text-neutral-400 text-lg max-w-2xl mx-auto font-light">
            Your privacy-first, local AI engine. Upload documents securely and explore them through natural language.
          </p>
        </header>

        <div className="grid grid-cols-1 md:grid-cols-[1fr_2fr] gap-8 items-start">
          <div className="bg-neutral-900 border border-neutral-800 rounded-2xl p-6 shadow-2xl backdrop-blur-xl sticky top-8">
            <h2 className="text-xl font-semibold mb-4 text-neutral-200">Documents</h2>
            <UploadZone />
          </div>
          <div className="bg-neutral-900 border border-neutral-800 rounded-2xl p-6 shadow-2xl backdrop-blur-xl">
             <SearchBar />
          </div>
        </div>
      </div>
    </div>
  );
}