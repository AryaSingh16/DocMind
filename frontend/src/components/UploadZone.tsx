"use client";

import { useState } from "react";
import { uploadDocument } from "@/lib/api";

export default function UploadZone() {
  const [status, setStatus] = useState("");
  const [isUploading, setIsUploading] = useState(false);
  const [uploadedName, setUploadedName] = useState("");

  async function handleChange(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;

    setStatus("Uploading securely...");
    setIsUploading(true);
    setUploadedName("");

    try {
      await uploadDocument(file);
      setUploadedName(file.name);
      setStatus("Upload successful!");
      setTimeout(() => setStatus(""), 3000);
    } catch (error: any) {
      setStatus(`Failed: ${error.message}`);
    } finally {
      setIsUploading(false);
      event.target.value = "";
    }
  }

  return (
    <div className="space-y-4">
      <div className="relative group cursor-pointer rounded-xl border-2 border-dashed border-neutral-700 bg-neutral-950/50 hover:border-indigo-500 hover:bg-neutral-900 transition-all duration-300 overflow-hidden">
        <input
          type="file"
          accept=".pdf,.txt"
          onChange={handleChange}
          disabled={isUploading}
          className="absolute inset-0 w-full h-full opacity-0 cursor-pointer disabled:cursor-not-allowed z-10"
        />
        <div className="p-8 text-center flex flex-col items-center justify-center gap-3">
          <div className={`p-3 rounded-full ${isUploading ? 'bg-indigo-500/20 text-indigo-400 animate-pulse' : 'bg-neutral-800 text-neutral-400 group-hover:bg-indigo-500/20 group-hover:text-indigo-400'} transition-colors`}>
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-6 h-6">
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 16.5V9.75m0 0l3 3m-3-3l-3 3M6.75 19.5a4.5 4.5 0 01-1.41-8.775 5.25 5.25 0 0110.233-2.33 3 3 0 013.758 3.848A3.752 3.752 0 0118 19.5H6.75z" />
            </svg>
          </div>
          <div className="space-y-1">
            <p className="text-sm font-medium text-neutral-300">
              {isUploading ? "Processing..." : "Click or drag file"}
            </p>
            <p className="text-xs text-neutral-500">PDF or TXT up to 10MB</p>
          </div>
        </div>
      </div>
      
      {uploadedName && (
        <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-neutral-800/60 border border-neutral-700 text-xs text-neutral-300">
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor" className="w-4 h-4 text-indigo-400 shrink-0">
            <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
          </svg>
          <span className="truncate font-medium">{uploadedName}</span>
        </div>
      )}

      {status && (
        <p className={`text-xs font-medium text-center px-3 py-2 rounded-lg backdrop-blur-sm animate-in fade-in slide-in-from-top-1 ${status.startsWith("Failed") ? "bg-red-500/10 text-red-400 border border-red-500/20" : "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"}`}>
          {status}
        </p>
      )}
    </div>
  );
}