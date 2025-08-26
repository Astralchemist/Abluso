import type { Metadata } from 'next'
import { Toaster } from 'react-hot-toast'
import { AuthProvider } from '@/lib/auth'
import { WebSocketProvider } from '@/lib/websocket-context'
import './globals.css'

export const metadata: Metadata = {
  title: 'ABLUSO - Advanced Threat Detection Platform',
  description: 'Comprehensive cybersecurity defense framework for SOC analysts, pentesters, and security professionals',
  keywords: 'cybersecurity, threat detection, SOC, penetration testing, security analysis',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="bg-background text-white min-h-screen font-sans">
        <AuthProvider>
          <WebSocketProvider>
            {children}
          </WebSocketProvider>
        </AuthProvider>
        <Toaster 
          position="top-right"
          toastOptions={{
            style: {
              background: '#27272a',
              color: '#ffffff',
              border: '1px solid #3f3f46',
            },
            success: {
              iconTheme: {
                primary: '#00ff88',
                secondary: '#27272a',
              },
            },
            error: {
              iconTheme: {
                primary: '#ff0040',
                secondary: '#27272a',
              },
            },
          }}
        />
      </body>
    </html>
  )
}