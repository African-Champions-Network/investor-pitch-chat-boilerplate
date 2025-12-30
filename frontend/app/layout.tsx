import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Investor Pitch Chat',
  description: 'Evidence-based Q&A for investors',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}

