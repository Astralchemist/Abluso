'use client'

import React from 'react'
import { motion } from 'framer-motion'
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
  ArrowRight,
  Lock,
  Brain
} from 'lucide-react'
import { useRouter } from 'next/navigation'

export default function Home() {
  const router = useRouter()

  const handleGetStarted = () => {
    router.push('/login')
  }

  const handleViewDocs = () => {
    router.push('/docs')
  }

  return (
    <div className="min-h-screen bg-background text-white">
      {/* Navigation Bar */}
      <nav className="fixed top-0 w-full z-50 bg-card border-b border-gray-600">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-3">
              <div className="relative">
                <div className="w-10 h-10 bg-accent rounded-lg flex items-center justify-center relative overflow-hidden">
                  <div className="absolute inset-0 bg-gradient-to-br from-accent/20 to-transparent"></div>
                  <Shield className="w-6 h-6 text-white relative z-10" />
                </div>
              </div>
              <div className="flex flex-col">
                <span className="text-xl font-bold text-white leading-none">ABLUSO</span>
                <span className="text-xs text-accent font-medium leading-none">SOC PLATFORM</span>
              </div>
            </div>

            <div className="flex items-center space-x-4">
              <button
                onClick={handleViewDocs}
                className="px-4 py-2 text-muted hover:text-accent transition-colors"
              >
                Documentation
              </button>
              <button
                onClick={() => router.push('/signup')}
                className="px-4 py-2 border border-gray-600 text-muted hover:border-accent hover:text-accent transition-colors rounded-lg"
              >
                Request Access
              </button>
              <button
                onClick={handleGetStarted}
                className="px-6 py-2 btn font-medium"
              >
                Access Platform
              </button>
            </div>
          </div>
        </div>
      </nav>
      
      {/* Hero Section */}
      <section className="flex min-h-screen pt-16">
        {/* Left Side - Header Content */}
        <div className="flex-1 flex flex-col justify-center px-12 lg:px-20 py-20">
          <div className="max-w-4xl">
            {/* Badge */}
            <div className="inline-flex items-center px-6 py-3 bg-accent/10 border border-accent/30 rounded-full text-accent text-base font-bold mb-12">
              <Shield className="w-5 h-5 mr-3" />
              AI-POWERED THREAT INTELLIGENCE
            </div>

            {/* Main Title */}
            <h1 className="text-6xl lg:text-8xl font-black mb-8 leading-tight">
              <span className="text-accent block mb-2">NEXT-GENERATION</span>
              <span className="text-white">SOC PLATFORM</span>
            </h1>

            {/* Description */}
            <p className="text-xl lg:text-2xl text-muted mb-12 leading-relaxed max-w-3xl">
              Advanced cybersecurity operations center designed for threat hunters and security analysts. 
              <span className="text-accent font-semibold block mt-2">Detect, analyze, and neutralize sophisticated attack chains before they compromise your infrastructure.</span>
            </p>

            {/* Key Features Preview */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-12">
              <div className="flex items-start space-x-3">
                <div className="w-8 h-8 bg-accent/20 rounded-lg flex items-center justify-center mt-1">
                  <Zap className="w-4 h-4 text-accent" />
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-white mb-1">Real-time Detection</h3>
                  <p className="text-sm text-muted">Advanced ML-powered threat identification</p>
                </div>
              </div>
              <div className="flex items-start space-x-3">
                <div className="w-8 h-8 bg-accent/20 rounded-lg flex items-center justify-center mt-1">
                  <Eye className="w-4 h-4 text-accent" />
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-white mb-1">24/7 Monitoring</h3>
                  <p className="text-sm text-muted">Continuous security operations coverage</p>
                </div>
              </div>
              <div className="flex items-start space-x-3">
                <div className="w-8 h-8 bg-accent/20 rounded-lg flex items-center justify-center mt-1">
                  <Terminal className="w-4 h-4 text-accent" />
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-white mb-1">Automated Response</h3>
                  <p className="text-sm text-muted">Instant threat containment and remediation</p>
                </div>
              </div>
            </div>

            {/* CTA Buttons */}
            <div className="flex flex-col sm:flex-row gap-6">
              <button
                onClick={handleGetStarted}
                className="btn text-lg px-8 py-4 flex items-center justify-center space-x-3"
              >
                <Lock className="w-6 h-6" />
                <span>ACCESS PLATFORM</span>
              </button>
              <button
                onClick={handleViewDocs}
                className="btn-secondary text-lg px-8 py-4 flex items-center justify-center space-x-3"
              >
                <Database className="w-6 h-6" />
                <span>DOCUMENTATION</span>
              </button>
            </div>
          </div>
        </div>

        {/* Right Side - Enhanced Dashboard Preview */}
        <div className="w-[600px] flex flex-col justify-center px-8 py-20 space-y-6">
          {/* Platform Metrics Card */}
          <div className="grid-card p-8">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-2xl font-bold text-white">Platform Metrics</h3>
              <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
            </div>
            <div className="grid grid-cols-2 gap-6">
              {keyStats.map((stat, index) => (
                <div key={index} className="text-center p-4 bg-background/50 rounded-lg">
                  <div className="text-3xl font-bold text-accent mb-2">{stat.value}</div>
                  <div className="text-sm text-muted">{stat.label}</div>
                </div>
              ))}
            </div>
          </div>
          
          {/* Live Threat Feed */}
          <div className="rgb-frame">
            <div className="bg-card rounded-md p-8">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-2xl font-bold text-white">Live Threat Feed</h3>
                <span className="text-xs text-accent font-mono">REAL-TIME</span>
              </div>
              <div className="space-y-4">
                <div className="flex items-center space-x-4 p-3 bg-background/30 rounded-lg">
                  <div className="w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
                  <div className="flex-1">
                    <div className="text-sm text-red-400 font-semibold">CRITICAL ALERT</div>
                    <div className="text-white">APT29 Campaign Detected</div>
                    <div className="text-xs text-muted">2 minutes ago • Endpoint #445</div>
                  </div>
                </div>
                <div className="flex items-center space-x-4 p-3 bg-background/30 rounded-lg">
                  <div className="w-3 h-3 bg-orange-500 rounded-full animate-pulse"></div>
                  <div className="flex-1">
                    <div className="text-sm text-orange-400 font-semibold">HIGH ALERT</div>
                    <div className="text-white">Lateral Movement Blocked</div>
                    <div className="text-xs text-muted">5 minutes ago • Network Segment B</div>
                  </div>
                </div>
                <div className="flex items-center space-x-4 p-3 bg-background/30 rounded-lg">
                  <div className="w-3 h-3 bg-yellow-500 rounded-full animate-pulse"></div>
                  <div className="flex-1">
                    <div className="text-sm text-yellow-400 font-semibold">MEDIUM ALERT</div>
                    <div className="text-white">Suspicious PowerShell Activity</div>
                    <div className="text-xs text-muted">12 minutes ago • Server-DC01</div>
                  </div>
                </div>
                <div className="flex items-center space-x-4 p-3 bg-background/30 rounded-lg">
                  <div className="w-3 h-3 bg-green-500 rounded-full"></div>
                  <div className="flex-1">
                    <div className="text-sm text-green-400 font-semibold">SYSTEM HEALTH</div>
                    <div className="text-white">All Detection Engines Online</div>
                    <div className="text-xs text-muted">Status: Operational • 99.9% uptime</div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* System Status Card */}
          <div className="grid-card p-6">
            <h3 className="text-lg font-bold text-white mb-4">Detection Engines</h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div className="flex items-center justify-between">
                <span className="text-muted">JIT Engine</span>
                <span className="text-green-400 flex items-center"><div className="w-2 h-2 bg-green-400 rounded-full mr-2"></div>Online</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted">Kernel Monitor</span>
                <span className="text-green-400 flex items-center"><div className="w-2 h-2 bg-green-400 rounded-full mr-2"></div>Online</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted">Persistence Hunter</span>
                <span className="text-green-400 flex items-center"><div className="w-2 h-2 bg-green-400 rounded-full mr-2"></div>Online</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-muted">GPU Security</span>
                <span className="text-green-400 flex items-center"><div className="w-2 h-2 bg-green-400 rounded-full mr-2"></div>Online</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-card">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl md:text-5xl font-bold text-primary-frost mb-6">
              Advanced Threat Detection
            </h2>
            <p className="text-xl text-primary-steel max-w-4xl mx-auto">
              Comprehensive protection against sophisticated attack vectors and advanced persistent threats
            </p>
          </motion.div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: index * 0.1 }}
                viewport={{ once: true }}
                className="soc-card p-6 hover-glow group cursor-pointer"
              >
                <div className="flex items-center mb-4">
                  <feature.icon className="w-8 h-8 text-accent-quantum mr-3 group-hover:animate-pulse" />
                  <h3 className="text-xl font-bold text-primary-frost">{feature.title}</h3>
                </div>
                <p className="text-primary-steel mb-4 leading-relaxed">{feature.description}</p>
                <div className="flex items-center text-accent-quantum group-hover:translate-x-2 transition-transform duration-200">
                  <span className="text-sm font-bold mr-1">LEARN MORE</span>
                  <ArrowRight className="w-4 h-4" />
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Security Promise Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            whileInView={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
            className="soc-card p-12"
          >
            <Shield className="w-16 h-16 text-accent-quantum mx-auto mb-6" />
            <h2 className="text-3xl md:text-4xl font-bold text-primary-frost mb-6">
              Built for Security Professionals
            </h2>
            <p className="text-lg text-primary-steel mb-8 leading-relaxed">
              Every component of ThreatGuard is designed with security-first principles, 
              zero-trust architecture, and real-world SOC operational requirements in mind.
            </p>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="text-center">
                <div className="text-2xl font-bold text-accent-quantum mb-2">99.7%</div>
                <div className="text-sm text-primary-steel">Detection Accuracy</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-accent-neural mb-2">&lt;2min</div>
                <div className="text-sm text-primary-steel">Average Response Time</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-accent-plasma mb-2">24/7</div>
                <div className="text-sm text-primary-steel">Continuous Monitoring</div>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-16 px-4 sm:px-6 lg:px-8 bg-card border-t border-gray-600">
        <div className="max-w-7xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
            {/* Company Info */}
            <div className="md:col-span-2">
              <div className="flex items-center space-x-3 mb-4">
                <div className="relative">
                  <div className="w-8 h-8 bg-accent rounded-lg flex items-center justify-center relative overflow-hidden">
                    <div className="absolute inset-0 bg-gradient-to-br from-accent/20 to-transparent"></div>
                    <Shield className="w-5 h-5 text-white relative z-10" />
                  </div>
                </div>
                <div className="flex flex-col">
                  <span className="text-lg font-bold text-white leading-none">ABLUSO</span>
                  <span className="text-xs text-accent font-medium leading-none">SOC PLATFORM</span>
                </div>
              </div>
              <p className="text-muted text-sm mb-4 max-w-md">
                Next-generation security operations center platform designed for threat hunters and security analysts. 
                Advanced threat detection and automated response capabilities.
              </p>
              <div className="flex items-center space-x-4">
                <div className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                  <span className="text-xs text-muted">System Operational</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-2 h-2 bg-accent rounded-full"></div>
                  <span className="text-xs text-muted">99.9% Uptime</span>
                </div>
              </div>
            </div>

            {/* Platform */}
            <div>
              <h4 className="text-white font-semibold mb-4">Platform</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="/dashboard" className="text-muted hover:text-accent transition-colors">Dashboard</a></li>
                <li><a href="/threats" className="text-muted hover:text-accent transition-colors">Threat Detection</a></li>
                <li><a href="/incidents" className="text-muted hover:text-accent transition-colors">Incidents</a></li>
                <li><a href="/analytics" className="text-muted hover:text-accent transition-colors">Analytics</a></li>
                <li><a href="/files" className="text-muted hover:text-accent transition-colors">File Analysis</a></li>
              </ul>
            </div>

            {/* Resources */}
            <div>
              <h4 className="text-white font-semibold mb-4">Resources</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="/docs" className="text-muted hover:text-accent transition-colors">Documentation</a></li>
                <li><a href="/login" className="text-muted hover:text-accent transition-colors">Login</a></li>
                <li><a href="/signup" className="text-muted hover:text-accent transition-colors">Request Access</a></li>
                <li><span className="text-muted">API Reference</span></li>
                <li><span className="text-muted">Support</span></li>
              </ul>
            </div>
          </div>

          <div className="border-t border-gray-600 pt-8">
            <div className="flex flex-col md:flex-row justify-between items-center">
              <p className="text-muted text-sm">
                © 2024 ABLUSO SOC Platform. Built for cybersecurity professionals.
              </p>
              <div className="flex items-center space-x-6 mt-4 md:mt-0">
                <div className="flex items-center space-x-2 text-xs">
                  <Terminal className="w-4 h-4 text-accent" />
                  <span className="text-muted">Advanced Behavioral Logic User Security Operations</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}

const keyStats = [
  { value: '99.7%', label: 'Detection Rate' },
  { value: '<2min', label: 'Response Time' },
  { value: '24/7', label: 'Monitoring' },
  { value: '0', label: 'False Positives' },
]

const features = [
  {
    icon: Zap,
    title: "Browser Exploit Detection",
    description: "Advanced JavaScript engine monitoring and JIT compilation analysis to detect V8 exploitation attempts in real-time."
  },
  {
    icon: Shield,
    title: "Kernel Protection",
    description: "Use-after-free vulnerability detection with kernel-level memory corruption monitoring and automated quarantine."
  },
  {
    icon: Eye,
    title: "Persistence Hunting",
    description: "Multi-vector persistence detection across WMI, systemd, registry, and mobile accessibility services."
  },
  {
    icon: Activity,
    title: "GPU Security Monitor",
    description: "Sandbox escape detection through GPU process behavior analysis and IPC communication monitoring."
  },
  {
    icon: Database,
    title: "Living-off-the-Land Detection",
    description: "Identifies abuse of legitimate system tools like PowerShell, WMI, and system binaries for malicious purposes."
  },
  {
    icon: AlertTriangle,
    title: "Attack Chain Correlation",
    description: "Full privilege escalation chain detection with multi-stage attack correlation and risk assessment."
  }
]