'use client'

import React, { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Shield,
  Brain,
  Search,
  FileText,
  MessageCircle,
  StopCircle,
  Plus,
  X,
  Zap,
  Eye,
  AlertTriangle
} from 'lucide-react'

interface FloatingAction {
  id: string
  name: string
  icon: React.ComponentType<any>
  color: string
  description: string
  action: () => void
  emergency?: boolean
}

const actions: FloatingAction[] = [
  {
    id: 'emergency',
    name: 'Emergency Stop',
    icon: StopCircle,
    color: 'bg-alert-critical hover:bg-alert-critical/80',
    description: 'Immediately halt all automated responses',
    emergency: true,
    action: () => console.log('Emergency stop activated')
  },
  {
    id: 'ai-analyze',
    name: 'AI Analyze',
    icon: Brain,
    color: 'bg-gradient-to-r from-accent-neural to-accent-neural/80',
    description: 'Trigger AI analysis on selected threats',
    action: () => console.log('AI analysis started')
  },
  {
    id: 'new-hunt',
    name: 'New Hunt',
    icon: Search,
    color: 'bg-accent-quantum hover:bg-accent-quantum/80',
    description: 'Start a new threat hunting session',
    action: () => console.log('New hunt started')
  },
  {
    id: 'report',
    name: 'Generate Report',
    icon: FileText,
    color: 'bg-primary-arctic hover:bg-primary-steel',
    description: 'Create incident or analysis report',
    action: () => console.log('Report generation started')
  },
  {
    id: 'collaborate',
    name: 'Collaborate',
    icon: MessageCircle,
    color: 'bg-accent-plasma hover:bg-accent-plasma/80',
    description: 'Share findings with team members',
    action: () => console.log('Collaboration started')
  }
]

export default function FloatingActionPanel() {
  const [isExpanded, setIsExpanded] = useState(false)
  const [isExecuting, setIsExecuting] = useState<string | null>(null)

  const executeAction = async (action: FloatingAction) => {
    if (action.emergency) {
      // Show confirmation for emergency actions
      if (confirm('Are you sure you want to execute an emergency stop? This will halt all automated systems.')) {
        setIsExecuting(action.id)
        action.action()
        setTimeout(() => setIsExecuting(null), 2000)
      }
    } else {
      setIsExecuting(action.id)
      action.action()
      setTimeout(() => setIsExecuting(null), 1500)
    }
  }

  return (
    <div className="floating-panel soc-card">
      {/* Emergency Button - Always Visible */}
      <motion.button
        onClick={() => executeAction(actions[0])}
        className={`w-14 h-14 rounded-full ${actions[0].color} text-white shadow-lg flex items-center justify-center mb-3 relative`}
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.95 }}
        animate={isExecuting === 'emergency' ? { 
          scale: [1, 1.2, 1],
          boxShadow: ['0 0 0 rgba(255, 59, 48, 0)', '0 0 20px rgba(255, 59, 48, 0.5)', '0 0 0 rgba(255, 59, 48, 0)']
        } : {}}
      >
        <StopCircle className="w-6 h-6" />
        {isExecuting === 'emergency' && (
          <motion.div
            className="absolute inset-0 rounded-full border-4 border-white"
            initial={{ scale: 0, opacity: 1 }}
            animate={{ scale: 2, opacity: 0 }}
            transition={{ duration: 1 }}
          />
        )}
      </motion.button>

      <AnimatePresence>
        {isExpanded && (
          <motion.div
            initial={{ opacity: 0, y: 20, scale: 0.8 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.8 }}
            transition={{ duration: 0.2, staggerChildren: 0.05 }}
            className="space-y-3 mb-4"
          >
            {actions.slice(1).map((action, index) => (
              <motion.button
                key={action.id}
                onClick={() => executeAction(action)}
                className={`w-full h-12 rounded-lg ${action.color} text-white shadow-lg flex items-center justify-center space-x-2 relative overflow-hidden group`}
                whileHover={{ scale: 1.02, x: -2 }}
                whileTap={{ scale: 0.98 }}
                initial={{ opacity: 0, x: 20 }}
                animate={{ 
                  opacity: 1, 
                  x: 0,
                  scale: isExecuting === action.id ? [1, 1.05, 1] : 1
                }}
                transition={{ delay: index * 0.05 }}
              >
                <action.icon className="w-5 h-5" />
                <span className="font-medium text-sm">{action.name}</span>
                
                {/* Execution Animation */}
                {isExecuting === action.id && (
                  <motion.div
                    className="absolute inset-0 bg-white/20"
                    initial={{ x: '-100%' }}
                    animate={{ x: '100%' }}
                    transition={{ duration: 1.5 }}
                  />
                )}
                
                {/* Hover Tooltip */}
                <div className="absolute right-full mr-2 px-3 py-1 bg-midnight-graphite text-primary-frost text-xs rounded whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none z-10">
                  {action.description}
                </div>
              </motion.button>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Expand/Collapse Toggle */}
      <motion.button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-12 h-12 bg-midnight-graphite hover:bg-midnight-slate text-primary-frost rounded-full shadow-lg flex items-center justify-center border border-primary-frost/20"
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        animate={{ 
          rotate: isExpanded ? 45 : 0,
          backgroundColor: isExpanded ? '#4A9EFF' : '#252A32'
        }}
      >
        {isExpanded ? (
          <X className="w-5 h-5" />
        ) : (
          <Plus className="w-5 h-5" />
        )}
      </motion.button>

      {/* Quick Status Indicator */}
      <div className="absolute -top-2 -left-2 w-4 h-4 bg-accent-quantum rounded-full pulse-animation border-2 border-midnight-charcoal"></div>
    </div>
  )
}

// AI Assistant Quick Panel Component
export function AIAssistantQuickPanel() {
  const [isVisible, setIsVisible] = useState(false)
  const [confidence, setConfidence] = useState(94)

  return (
    <motion.div
      className={`fixed bottom-20 right-80 transition-all duration-300 ${
        isVisible ? 'opacity-100 translate-x-0' : 'opacity-0 translate-x-10 pointer-events-none'
      }`}
    >
      <div className="soc-card p-4 max-w-sm">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center space-x-2">
            <Brain className="w-5 h-5 text-accent-neural" />
            <span className="font-bold text-primary-frost">AI Analyst</span>
          </div>
          <div className="text-xs text-primary-steel">
            Confidence: {confidence}%
          </div>
        </div>
        
        <p className="text-sm text-primary-frost mb-3">
          "High-confidence kernel exploit detected. Attack pattern matches APT29 TTPs with 87% similarity."
        </p>
        
        <div className="space-y-2">
          <div className="text-xs font-bold text-accent-neural mb-1">RECOMMENDED ACTIONS:</div>
          <div className="space-y-1 text-xs">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="w-3 h-3 text-alert-critical" />
              <span className="text-primary-frost">Immediate isolation (Critical)</span>
            </div>
            <div className="flex items-center space-x-2">
              <Eye className="w-3 h-3 text-alert-high" />
              <span className="text-primary-frost">Memory dump analysis (High)</span>
            </div>
            <div className="flex items-center space-x-2">
              <Search className="w-3 h-3 text-alert-medium" />
              <span className="text-primary-frost">Hunt similar patterns (Medium)</span>
            </div>
          </div>
        </div>
        
        <div className="flex space-x-2 mt-4">
          <button className="flex-1 px-3 py-1.5 bg-accent-neural text-white text-xs rounded font-medium hover:bg-accent-neural/80 transition-colors">
            Auto-Execute
          </button>
          <button className="flex-1 px-3 py-1.5 border border-accent-neural text-accent-neural text-xs rounded font-medium hover:bg-accent-neural hover:text-white transition-colors">
            Ask AI
          </button>
        </div>
      </div>
    </motion.div>
  )
}