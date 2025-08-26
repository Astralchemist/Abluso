'use client'

import React, { useState } from 'react'
import { 
  Shield, 
  Activity, 
  Zap, 
  Eye, 
  Terminal, 
  Database, 
  AlertTriangle, 
  TrendingUp,
  ChevronRight,
  BookOpen,
  Users,
  Settings,
  FileText,
  Monitor,
  Bell,
  Lock,
  Wifi,
  HardDrive,
  Cpu,
  Network
} from 'lucide-react'
import Navbar from '@/components/Navbar'

interface DocSection {
  id: string
  title: string
  icon: any
  subsections?: { id: string; title: string }[]
}

const docSections: DocSection[] = [
  {
    id: 'overview',
    title: 'Platform Overview',
    icon: Shield,
    subsections: [
      { id: 'what-is-abluso', title: 'What is ABLUSO?' },
      { id: 'key-features', title: 'Key Features' },
      { id: 'architecture', title: 'System Architecture' }
    ]
  },
  {
    id: 'getting-started',
    title: 'Getting Started',
    icon: BookOpen,
    subsections: [
      { id: 'quick-start', title: 'Quick Start Guide' },
      { id: 'user-roles', title: 'User Roles & Permissions' },
      { id: 'first-login', title: 'First Time Login' }
    ]
  },
  {
    id: 'dashboard',
    title: 'Dashboard Guide',
    icon: Monitor,
    subsections: [
      { id: 'dashboard-overview', title: 'Dashboard Overview' },
      { id: 'threat-metrics', title: 'Understanding Threat Metrics' },
      { id: 'system-status', title: 'System Status Indicators' }
    ]
  }
]

export default function DocsPage() {
  const [activeSection, setActiveSection] = useState('overview')

  const scrollToSection = (sectionId: string) => {
    setActiveSection(sectionId)
    const element = document.getElementById(sectionId)
    if (element) {
      element.scrollIntoView({ behavior: 'smooth' })
    }
  }

  return (
    <div className="min-h-screen bg-background">
      <Navbar />
      
      <div className="flex">
        {/* Sidebar */}
        <aside className="w-80 min-h-screen bg-card border-r border-gray-600 fixed left-0 top-16 overflow-y-auto z-10">
          <div className="p-6">
            <div className="flex items-center mb-8">
              <BookOpen className="w-8 h-8 text-accent mr-3" />
              <h1 className="text-2xl font-bold text-white">ABLUSO Docs</h1>
            </div>
            
            <nav className="space-y-2">
              {docSections.map((section) => (
                <div key={section.id}>
                  <button
                    onClick={() => scrollToSection(section.id)}
                    className={`w-full flex items-center px-3 py-2 text-left rounded-lg transition-all duration-200 ${
                      activeSection === section.id 
                        ? 'bg-accent text-white' 
                        : 'text-muted hover:text-accent hover:bg-gray-700'
                    }`}
                  >
                    <section.icon className="w-5 h-5 mr-3" />
                    <span className="font-medium">{section.title}</span>
                  </button>
                  
                  {section.subsections && activeSection === section.id && (
                    <div className="ml-8 mt-2 space-y-1">
                      {section.subsections.map((subsection) => (
                        <button
                          key={subsection.id}
                          onClick={() => scrollToSection(subsection.id)}
                          className="block w-full text-left px-3 py-1 text-sm text-muted hover:text-accent transition-colors"
                        >
                          {subsection.title}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </nav>
          </div>
        </aside>

        {/* Main Content */}
        <main className="flex-1 ml-80 p-12 pt-24">
          <div className="max-w-4xl space-y-12">
            
            {/* Platform Overview */}
            <section id="overview" className="scroll-mt-24">
              <h2 className="text-3xl font-bold text-white mb-6 flex items-center">
                <Shield className="w-8 h-8 text-accent mr-3" />
                Platform Overview
              </h2>
              
              <div id="what-is-abluso" className="mb-8 scroll-mt-24">
                <h3 className="text-2xl font-semibold text-white mb-4">What is ABLUSO?</h3>
                <div className="text-muted space-y-4">
                  <p>
                    ABLUSO (Advanced Behavioral Logic User Security Operations) is a comprehensive cybersecurity defense framework 
                    designed for SOC analysts, penetration testers, and security professionals. It provides advanced threat detection 
                    capabilities against sophisticated attack vectors and persistent threats.
                  </p>
                  <p>
                    The platform combines multiple detection engines, real-time monitoring, and intelligent analysis to identify 
                    and respond to security incidents before they compromise your infrastructure.
                  </p>
                </div>
              </div>

              <div id="key-features" className="mb-8 scroll-mt-24">
                <h3 className="text-2xl font-semibold text-white mb-4">Key Features</h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="grid-card p-6">
                    <div className="flex items-center mb-4">
                      <Zap className="w-6 h-6 text-accent mr-3" />
                      <h4 className="text-lg font-medium text-white">Browser Exploit Detection</h4>
                    </div>
                    <p className="text-muted text-sm">
                      Advanced JavaScript engine monitoring and JIT compilation analysis to detect V8 exploitation attempts in real-time.
                    </p>
                  </div>
                  <div className="grid-card p-6">
                    <div className="flex items-center mb-4">
                      <Shield className="w-6 h-6 text-accent mr-3" />
                      <h4 className="text-lg font-medium text-white">Kernel Protection</h4>
                    </div>
                    <p className="text-muted text-sm">
                      Use-after-free vulnerability detection with kernel-level memory corruption monitoring and automated quarantine.
                    </p>
                  </div>
                  <div className="grid-card p-6">
                    <div className="flex items-center mb-4">
                      <Eye className="w-6 h-6 text-accent mr-3" />
                      <h4 className="text-lg font-medium text-white">Persistence Hunting</h4>
                    </div>
                    <p className="text-muted text-sm">
                      Multi-vector persistence detection across WMI, systemd, registry, and mobile accessibility services.
                    </p>
                  </div>
                  <div className="grid-card p-6">
                    <div className="flex items-center mb-4">
                      <Activity className="w-6 h-6 text-accent mr-3" />
                      <h4 className="text-lg font-medium text-white">GPU Security Monitor</h4>
                    </div>
                    <p className="text-muted text-sm">
                      Sandbox escape detection through GPU process behavior analysis and IPC communication monitoring.
                    </p>
                  </div>
                </div>
              </div>

              <div id="architecture" className="mb-8 scroll-mt-24">
                <h3 className="text-2xl font-semibold text-white mb-4">System Architecture</h3>
                <div className="text-muted space-y-4">
                  <p>
                    ABLUSO uses a distributed architecture with multiple specialized detection engines:
                  </p>
                  <ul className="list-disc list-inside space-y-2 ml-4">
                    <li><strong className="text-white">JIT Detection Engine</strong> - Monitors JavaScript compilation for exploit attempts</li>
                    <li><strong className="text-white">Kernel Monitor</strong> - Tracks kernel-level memory operations and system calls</li>
                    <li><strong className="text-white">Persistence Hunter</strong> - Scans for persistence mechanisms across multiple vectors</li>
                    <li><strong className="text-white">GPU Security Monitor</strong> - Analyzes GPU process behavior for sandbox escapes</li>
                    <li><strong className="text-white">LOTL Detection</strong> - Identifies abuse of legitimate system tools</li>
                    <li><strong className="text-white">Attack Chain Correlator</strong> - Links related attack activities</li>
                  </ul>
                </div>
              </div>
            </section>

            {/* Getting Started */}
            <section id="getting-started" className="scroll-mt-24">
              <h2 className="text-3xl font-bold text-white mb-6 flex items-center">
                <BookOpen className="w-8 h-8 text-accent mr-3" />
                Getting Started
              </h2>

              <div id="quick-start" className="mb-8 scroll-mt-24">
                <h3 className="text-2xl font-semibold text-white mb-4">Quick Start Guide</h3>
                <div className="grid-card p-6">
                  <div className="space-y-4">
                    <div className="flex items-start">
                      <div className="w-8 h-8 bg-accent text-white rounded-full flex items-center justify-center font-bold text-sm mr-4 mt-1">1</div>
                      <div>
                        <h4 className="text-white font-medium">Access the Platform</h4>
                        <p className="text-muted text-sm">Navigate to the ABLUSO web interface and log in with your credentials.</p>
                      </div>
                    </div>
                    <div className="flex items-start">
                      <div className="w-8 h-8 bg-accent text-white rounded-full flex items-center justify-center font-bold text-sm mr-4 mt-1">2</div>
                      <div>
                        <h4 className="text-white font-medium">Review Dashboard</h4>
                        <p className="text-muted text-sm">Check the main dashboard for current threat status and system health.</p>
                      </div>
                    </div>
                    <div className="flex items-start">
                      <div className="w-8 h-8 bg-accent text-white rounded-full flex items-center justify-center font-bold text-sm mr-4 mt-1">3</div>
                      <div>
                        <h4 className="text-white font-medium">Configure Detection Engines</h4>
                        <p className="text-muted text-sm">Ensure all relevant detection engines are enabled for your environment.</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </section>

          </div>
        </main>
      </div>
    </div>
  )
}