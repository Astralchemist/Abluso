'use client'

import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  AlertTriangle, 
  Search, 
  Brain, 
  Zap, 
  BarChart3, 
  Settings,
  Shield,
  Activity,
  Target,
  Bot,
  ChevronLeft,
  ChevronRight,
  Home,
  Eye,
  Network,
  Database,
  PlayCircle,
  FileText,
  TrendingUp,
  HeartHandshake
} from 'lucide-react'
import { useAuth } from '@/lib/auth'

interface SidebarProps {
  currentPath?: string
}

interface NavSection {
  title: string
  items: NavItem[]
  badge?: number
  color?: string
}

interface NavItem {
  name: string
  href: string
  icon: React.ComponentType<any>
  badge?: number
  children?: NavItem[]
}

const navSections: NavSection[] = [
  {
    title: 'ACTIVE THREATS',
    color: 'text-alert-critical',
    badge: 3,
    items: [
      { name: 'Critical Incidents', href: '/incidents/critical', icon: AlertTriangle, badge: 3 },
      { name: 'Investigation Queue', href: '/investigations', icon: Search, badge: 7 },
      { name: 'Auto-Triage Results', href: '/triage', icon: Target, badge: 12 }
    ]
  },
  {
    title: 'THREAT HUNTING',
    color: 'text-primary-arctic',
    items: [
      { name: 'Browser Exploits', href: '/hunting/browser', icon: Shield },
      { name: 'Kernel Monitoring', href: '/hunting/kernel', icon: Activity },
      { name: 'Persistence Detection', href: '/hunting/persistence', icon: Eye },
      { name: 'Network Analysis', href: '/hunting/network', icon: Network }
    ]
  },
  {
    title: 'AI INTELLIGENCE',
    color: 'text-accent-neural',
    items: [
      { name: 'Behavioral Anomalies', href: '/ai/behavior', icon: Brain },
      { name: 'Predictive Alerts', href: '/ai/predictions', icon: TrendingUp },
      { name: 'Pattern Recognition', href: '/ai/patterns', icon: Target },
      { name: 'False Positive Learning', href: '/ai/learning', icon: Bot }
    ]
  },
  {
    title: 'AUTOMATION',
    color: 'text-accent-quantum',
    items: [
      { name: 'Active Playbooks', href: '/automation/playbooks', icon: PlayCircle },
      { name: 'Response Templates', href: '/automation/templates', icon: FileText },
      { name: 'Quarantine Actions', href: '/automation/quarantine', icon: Shield },
      { name: 'Evidence Collection', href: '/automation/evidence', icon: Database }
    ]
  },
  {
    title: 'ANALYTICS',
    color: 'text-primary-steel',
    items: [
      { name: 'Attack Timelines', href: '/analytics/timeline', icon: BarChart3 },
      { name: 'MITRE ATT&CK Mapping', href: '/analytics/mitre', icon: Target },
      { name: 'Threat Landscape', href: '/analytics/landscape', icon: TrendingUp },
      { name: 'Performance Metrics', href: '/analytics/metrics', icon: Activity }
    ]
  },
  {
    title: 'SYSTEM HEALTH',
    color: 'text-accent-plasma',
    items: [
      { name: 'Detection Engines', href: '/system/engines', icon: Activity },
      { name: 'Data Connectors', href: '/system/connectors', icon: Network },
      { name: 'Resource Usage', href: '/system/resources', icon: BarChart3 },
      { name: 'Configuration', href: '/system/config', icon: Settings }
    ]
  }
]

export default function Sidebar({ currentPath = '' }: SidebarProps) {
  const [isCollapsed, setIsCollapsed] = useState(false)
  const [expandedSections, setExpandedSections] = useState<string[]>(['ACTIVE THREATS'])
  const { user } = useAuth()

  const toggleSection = (sectionTitle: string) => {
    setExpandedSections(prev => 
      prev.includes(sectionTitle)
        ? prev.filter(s => s !== sectionTitle)
        : [...prev, sectionTitle]
    )
  }

  return (
    <motion.div 
      className={`fixed left-0 top-0 h-full bg-midnight-charcoal border-r border-primary-frost/10 z-600 transition-all duration-300 ${
        isCollapsed ? 'w-20' : 'w-64'
      }`}
      initial={{ x: -100, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ duration: 0.3 }}
    >
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-primary-frost/10">
        {!isCollapsed && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex items-center space-x-2"
          >
            <Shield className="w-8 h-8 text-accent-quantum" />
            <div>
              <h1 className="text-xl font-bold text-primary-frost">ThreatGuard</h1>
              <p className="text-xs text-primary-steel">SOC Operations</p>
            </div>
          </motion.div>
        )}
        
        <button
          onClick={() => setIsCollapsed(!isCollapsed)}
          className="p-2 rounded-lg hover:bg-midnight-graphite transition-colors hover-glow"
        >
          {isCollapsed ? (
            <ChevronRight className="w-5 h-5 text-primary-steel" />
          ) : (
            <ChevronLeft className="w-5 h-5 text-primary-steel" />
          )}
        </button>
      </div>

      {/* Navigation */}
      <div className="flex-1 overflow-y-auto py-4 space-y-2">
        {/* Dashboard Link */}
        <div className="px-4 mb-4">
          <motion.a
            href="/dashboard"
            className={`flex items-center space-x-3 p-3 rounded-lg transition-all duration-200 ${
              currentPath === '/dashboard' 
                ? 'nav-item-active text-primary-frost' 
                : 'text-primary-steel hover:text-primary-arctic hover:bg-midnight-graphite'
            }`}
            whileHover={{ x: 2 }}
            whileTap={{ scale: 0.98 }}
          >
            <Home className="w-5 h-5" />
            {!isCollapsed && <span className="font-medium">Dashboard</span>}
          </motion.a>
        </div>

        {/* Navigation Sections */}
        {navSections.map((section) => (
          <div key={section.title} className="px-4">
            <motion.button
              onClick={() => !isCollapsed && toggleSection(section.title)}
              className={`w-full flex items-center justify-between p-2 mb-2 text-left rounded-lg transition-colors ${
                isCollapsed ? 'cursor-default' : 'hover:bg-midnight-graphite'
              }`}
              whileHover={!isCollapsed ? { x: 2 } : {}}
            >
              <div className="flex items-center space-x-2">
                {!isCollapsed && (
                  <>
                    <span className={`text-xs font-bold tracking-wider ${section.color}`}>
                      {section.title}
                    </span>
                    {section.badge && (
                      <span className="px-2 py-0.5 bg-alert-critical text-white text-xs rounded-full pulse-animation">
                        {section.badge}
                      </span>
                    )}
                  </>
                )}
              </div>
              {!isCollapsed && section.items.length > 0 && (
                <motion.div
                  animate={{ 
                    rotate: expandedSections.includes(section.title) ? 90 : 0 
                  }}
                  transition={{ duration: 0.2 }}
                >
                  <ChevronRight className="w-4 h-4 text-primary-steel" />
                </motion.div>
              )}
            </motion.button>

            <AnimatePresence>
              {(expandedSections.includes(section.title) || isCollapsed) && (
                <motion.div
                  initial={!isCollapsed ? { opacity: 0, height: 0 } : {}}
                  animate={!isCollapsed ? { opacity: 1, height: 'auto' } : {}}
                  exit={!isCollapsed ? { opacity: 0, height: 0 } : {}}
                  transition={{ duration: 0.2 }}
                  className="space-y-1"
                >
                  {section.items.map((item) => (
                    <motion.a
                      key={item.name}
                      href={item.href}
                      className={`flex items-center justify-between p-2 ml-2 rounded-lg transition-all duration-200 ${
                        currentPath === item.href
                          ? 'bg-accent-neural/20 text-primary-frost border-l-2 border-primary-arctic'
                          : 'text-primary-steel hover:text-primary-arctic hover:bg-midnight-graphite/50'
                      }`}
                      whileHover={{ x: 4 }}
                      whileTap={{ scale: 0.98 }}
                    >
                      <div className="flex items-center space-x-3">
                        <item.icon className={`w-4 h-4 ${isCollapsed ? 'w-5 h-5' : ''}`} />
                        {!isCollapsed && (
                          <span className="text-sm font-medium">{item.name}</span>
                        )}
                      </div>
                      {!isCollapsed && item.badge && item.badge > 0 && (
                        <span className={`px-1.5 py-0.5 text-xs font-bold rounded-full ${
                          item.badge > 5 ? 'bg-alert-critical text-white' : 'bg-alert-medium text-midnight-charcoal'
                        }`}>
                          {item.badge}
                        </span>
                      )}
                    </motion.a>
                  ))}
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        ))}
      </div>

      {/* User Info (Bottom) */}
      {!isCollapsed && user && (
        <motion.div 
          className="p-4 border-t border-primary-frost/10"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <div className="flex items-center space-x-3 p-3 rounded-lg bg-midnight-graphite">
            <div className="w-8 h-8 bg-accent-neural rounded-full flex items-center justify-center">
              <span className="text-sm font-bold text-white">
                {user.full_name ? user.full_name.charAt(0) : user.email.charAt(0)}
              </span>
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-primary-frost truncate">
                {user.full_name || 'Security Analyst'}
              </p>
              <p className="text-xs text-primary-steel truncate">
                {user.role} • Level 3
              </p>
            </div>
            <div className="w-2 h-2 bg-accent-quantum rounded-full pulse-animation"></div>
          </div>
        </motion.div>
      )}
    </motion.div>
  )
}