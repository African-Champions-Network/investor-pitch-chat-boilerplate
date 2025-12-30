'use client';

import React from 'react';
import { FileText } from 'lucide-react';

interface CitationProps {
  path: string;
  anchor: string;
}

export function Citation({ path, anchor }: CitationProps) {
  return (
    <div className="flex items-center text-sm text-gray-600 dark:text-gray-400">
      <FileText className="h-3 w-3 mr-2" />
      <span className="font-mono text-xs">
        {path}
        {anchor && ` — ${anchor}`}
      </span>
    </div>
  );
}
