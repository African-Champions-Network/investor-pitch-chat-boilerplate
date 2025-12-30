'use client';

import { ChatWindow } from '@/components/chat/ChatWindow';

export default function Home() {
  // In production, get from auth context
  const investorId = 'demo-investor-1';
  const investorName = 'Demo Investor';

  return (
    <main className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <ChatWindow investorId={investorId} investorName={investorName} />
    </main>
  );
}

