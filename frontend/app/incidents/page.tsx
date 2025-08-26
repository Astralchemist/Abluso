'use client'

import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  AlertTriangle, 
  Shield, 
  Clock, 
  User, 
  CheckCircle,
  XCircle,
  Eye,
  Play,
  Pause,
  FastForward,
  RotateCcw,
  FileText,
  MessageSquare,
  Link,
  Flag,
  Zap,
  Activity,
  Search,
  Filter,
  Plus,
  Edit,
  Save,
  X
} from 'lucide-react'
import Navbar from '@/components/Navbar'

interface IncidentAction {
  id: string
  type: 'isolate' | 'block' | 'scan' | 'notify' | 'escalate' | 'document'
  description: string
  timestamp: string
  user: string
  status: 'pending' | 'in_progress' | 'completed' | 'failed'
  result?: string
}

interface Incident {
  id: string
  title: string
  severity: 'low' | 'medium' | 'high' | 'critical'
  status: 'open' | 'investigating' | 'contained' | 'resolved' | 'closed'
  description: string
  created_at: string
  updated_at: string
  assigned_to: string
  category: string
  affected_systems: string[]
  threat_indicators: string[]
  actions: IncidentAction[]
  timeline: Array<{
    timestamp: string
    event: string
    user: string
    details?: string
  }>
}

// Mock incident data
const mockIncidents: Incident[] = [
  {
    id: 'INC-2024-001',
    title: 'Advanced Persistent Threat - Browser Exploit Chain',
    severity: 'critical',
    status: 'investigating',
    description: 'Sophisticated multi-stage attack detected involving V8 JIT exploitation followed by sandbox escape attempts.',
    created_at: '2024-01-15T10:30:00Z',
    updated_at: '2024-01-15T14:22:00Z',
    assigned_to: 'Senior Analyst John Doe',
    category: 'Advanced Threat',
    affected_systems: ['WORKSTATION-047', 'SERVER-DC-01'],
    threat_indicators: ['192.168.1.45', 'malicious.domain.com', 'SHA256:a1b2c3...'],
    actions: [
      {
        id: 'ACT-001',
        type: 'isolate',
        description: 'Isolate affected workstation from network',
        timestamp: '2024-01-15T10:35:00Z',
        user: 'John Doe',
        status: 'completed',
        result: 'Workstation successfully isolated'
      },
      {
        id: 'ACT-002',
        type: 'scan',
        description: 'Deep forensic analysis of system memory',
        timestamp: '2024-01-15T11:00:00Z',
        user: 'John Doe',
        status: 'in_progress'
      }
    ],
    timeline: [
      {
        timestamp: '2024-01-15T10:30:00Z',
        event: 'Incident created',
        user: 'System',
        details: 'Automated detection by JIT Detection Engine'
      },
      {
        timestamp: '2024-01-15T10:32:00Z',
        event: 'Assigned to analyst',
        user: 'SOC Manager',
        details: 'Escalated due to critical severity'
      },
      {
        timestamp: '2024-01-15T10:35:00Z',
        event: 'Containment action initiated',
        user: 'John Doe',
        details: 'Network isolation of affected systems'
      }
    ]
  },
  {
    id: 'INC-2024-002',
    title: 'Suspicious WMI Persistence Mechanism',
    severity: 'high',
    status: 'contained',
    description: 'Malicious WMI event consumer detected attempting to establish persistence.',
    created_at: '2024-01-15T08:15:00Z',
    updated_at: '2024-01-15T12:45:00Z',
    assigned_to: 'Analyst Jane Smith',
    category: 'Persistence',
    affected_systems: ['SERVER-WEB-02'],
    threat_indicators: ['WMI Event Consumer', 'PowerShell Script'],
    actions: [
      {
        id: 'ACT-003',
        type: 'block',
        description: 'Block WMI event consumer',
        timestamp: '2024-01-15T08:20:00Z',
        user: 'Jane Smith',
        status: 'completed',
        result: 'Malicious WMI consumer removed'
      }
    ],
    timeline: [
      {
        timestamp: '2024-01-15T08:15:00Z',
        event: 'Incident created',
        user: 'System'
      },
      {
        timestamp: '2024-01-15T08:17:00Z',
        event: 'Initial analysis completed',
        user: 'Jane Smith'
      }
    ]
  }
]

const severityColors = {
  low: 'text-blue-400 bg-blue-400/10 border-blue-400/20',
  medium: 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20',
  high: 'text-orange-400 bg-orange-400/10 border-orange-400/20',
  critical: 'text-red-400 bg-red-400/10 border-red-400/20'
}

const statusColors = {
  open: 'text-red-400 bg-red-400/10',
  investigating: 'text-yellow-400 bg-yellow-400/10',
  contained: 'text-orange-400 bg-orange-400/10',
  resolved: 'text-green-400 bg-green-400/10',
  closed: 'text-gray-400 bg-gray-400/10'
}

const actionIcons = {
  isolate: Shield,
  block: XCircle,
  scan: Eye,
  notify: MessageSquare,
  escalate: Flag,
  document: FileText
}

export default function IncidentsPage() {
  const [incidents, setIncidents] = useState<Incident[]>(mockIncidents)
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null)
  const [activeTab, setActiveTab] = useState<'details' | 'actions' | 'timeline'>('details')
  const [showCreateIncident, setShowCreateIncident] = useState(false)
  const [newAction, setNewAction] = useState({ type: 'scan', description: '' })
  const [filters, setFilters] = useState({
    severity: '',
    status: '',
    search: ''
  })

  const filteredIncidents = incidents.filter(incident => {
    if (filters.severity && incident.severity !== filters.severity) return false
    if (filters.status && incident.status !== filters.status) return false
    if (filters.search) {
      const search = filters.search.toLowerCase()
      return incident.title.toLowerCase().includes(search) ||
             incident.description.toLowerCase().includes(search) ||
             incident.id.toLowerCase().includes(search)
    }
    return true
  })

  const handleAddAction = () => {
    if (!selectedIncident || !newAction.description.trim()) return

    const action: IncidentAction = {
      id: `ACT-${Date.now()}`,
      type: newAction.type as any,
      description: newAction.description,
      timestamp: new Date().toISOString(),
      user: 'Current User',
      status: 'pending'
    }

    setSelectedIncident(prev => prev ? {
      ...prev,
      actions: [...prev.actions, action],
      timeline: [...prev.timeline, {
        timestamp: new Date().toISOString(),
        event: 'Action added',
        user: 'Current User',
        details: newAction.description
      }]
    } : null)

    setNewAction({ type: 'scan', description: '' })
  }

  const handleUpdateIncidentStatus = (incidentId: string, newStatus: Incident['status']) => {
    setIncidents(prev => prev.map(inc => 
      inc.id === incidentId ? { 
        ...inc, 
        status: newStatus,
        updated_at: new Date().toISOString()
      } : inc
    ))

    if (selectedIncident?.id === incidentId) {
      setSelectedIncident(prev => prev ? { 
        ...prev, 
        status: newStatus,
        updated_at: new Date().toISOString()
      } : null)
    }
  }

  return (
    <div className="min-h-screen bg-dark-50">
      <Navbar />
      
      <div className="pt-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="flex items-center justify-between mb-8">
            <div>
              <h1 className="text-3xl font-bold text-white mb-2">Incident Response Center</h1>
              <p className="text-dark-500">Coordinate and manage security incident response workflows</p>
            </div>
            <button
              onClick={() => setShowCreateIncident(true)}
              className="flex items-center space-x-2 px-6 py-3 bg-cyber-green text-dark-50 font-semibold rounded-lg hover:bg-cyber-green/80 transition-colors"
            >
              <Plus className="w-5 h-5" />
              <span>Create Incident</span>
            </button>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div className="terminal-border rounded-lg p-4 bg-dark-100">
              <div className="flex items-center space-x-3">
                <AlertTriangle className="w-8 h-8 text-red-400" />
                <div>
                  <p className="text-2xl font-bold text-white font-mono">
                    {incidents.filter(i => i.status === 'open').length}
                  </p>
                  <p className="text-dark-400 text-sm">Open Incidents</p>
                </div>
              </div>
            </div>
            <div className="terminal-border rounded-lg p-4 bg-dark-100">
              <div className="flex items-center space-x-3">
                <Activity className="w-8 h-8 text-yellow-400" />
                <div>
                  <p className="text-2xl font-bold text-white font-mono">
                    {incidents.filter(i => i.status === 'investigating').length}
                  </p>
                  <p className="text-dark-400 text-sm">Investigating</p>
                </div>
              </div>
            </div>
            <div className="terminal-border rounded-lg p-4 bg-dark-100">
              <div className="flex items-center space-x-3">
                <Shield className="w-8 h-8 text-orange-400" />
                <div>
                  <p className="text-2xl font-bold text-white font-mono">
                    {incidents.filter(i => i.status === 'contained').length}
                  </p>
                  <p className="text-dark-400 text-sm">Contained</p>
                </div>
              </div>
            </div>
            <div className="terminal-border rounded-lg p-4 bg-dark-100">
              <div className="flex items-center space-x-3">
                <CheckCircle className="w-8 h-8 text-green-400" />
                <div>
                  <p className="text-2xl font-bold text-white font-mono">
                    {incidents.filter(i => i.status === 'resolved').length}
                  </p>
                  <p className="text-dark-400 text-sm">Resolved</p>
                </div>
              </div>
            </div>
          </div>

          {/* Filters */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="relative">
              <Search className="absolute left-3 top-3 w-4 h-4 text-dark-400" />
              <input
                type="text"
                placeholder="Search incidents..."
                value={filters.search}
                onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
                className="w-full pl-10 pr-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white placeholder-dark-400 focus:border-cyber-green focus:outline-none"
              />
            </div>
            <select
              value={filters.severity}
              onChange={(e) => setFilters(prev => ({ ...prev, severity: e.target.value }))}
              className="px-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
            >
              <option value="">All Severities</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
            <select
              value={filters.status}
              onChange={(e) => setFilters(prev => ({ ...prev, status: e.target.value }))}
              className="px-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
            >
              <option value="">All Statuses</option>
              <option value="open">Open</option>
              <option value="investigating">Investigating</option>
              <option value="contained">Contained</option>
              <option value="resolved">Resolved</option>
              <option value="closed">Closed</option>
            </select>
          </div>

          {/* Main Content */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
            {/* Incidents List */}
            <div className="xl:col-span-1">
              <div className="terminal-border rounded-lg p-6 bg-dark-100">
                <h2 className="text-xl font-semibold text-white mb-4">
                  Incidents ({filteredIncidents.length})
                </h2>

                <div className="space-y-4 max-h-[600px] overflow-y-auto">
                  <AnimatePresence>
                    {filteredIncidents.map((incident, index) => (
                      <motion.div
                        key={incident.id}
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -20 }}
                        transition={{ delay: index * 0.05 }}
                        className={`p-4 rounded-lg border cursor-pointer transition-all duration-300 ${
                          selectedIncident?.id === incident.id 
                            ? 'border-cyber-green bg-dark-50 cyber-glow' 
                            : 'border-dark-300 bg-dark-200 hover:border-cyber-green/50'
                        }`}
                        onClick={() => setSelectedIncident(incident)}
                      >
                        <div className="flex items-start justify-between mb-2">
                          <div className="flex-1 min-w-0">
                            <h3 className="text-white font-medium text-sm truncate">{incident.title}</h3>
                            <p className="text-dark-400 text-xs mt-1">{incident.id}</p>
                          </div>
                          <div className="flex flex-col items-end space-y-1 ml-2">
                            <span className={`px-2 py-1 rounded-full text-xs font-medium border ${severityColors[incident.severity]}`}>
                              {incident.severity.toUpperCase()}
                            </span>
                            <span className={`px-2 py-1 rounded-full text-xs ${statusColors[incident.status]}`}>
                              {incident.status.toUpperCase()}
                            </span>
                          </div>
                        </div>
                        <div className="text-xs text-dark-400 space-y-1">
                          <p>Assigned: {incident.assigned_to}</p>
                          <p>Updated: {new Date(incident.updated_at).toLocaleString()}</p>
                        </div>
                      </motion.div>
                    ))}
                  </AnimatePresence>
                </div>
              </div>
            </div>

            {/* Incident Details */}
            <div className="xl:col-span-2">
              <AnimatePresence mode="wait">
                {selectedIncident ? (
                  <motion.div
                    key={selectedIncident.id}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -20 }}
                    className="terminal-border rounded-lg p-6 bg-dark-100"
                  >
                    {/* Header */}
                    <div className="flex items-start justify-between mb-6">
                      <div className="flex-1">
                        <h3 className="text-xl font-semibold text-white mb-2">{selectedIncident.title}</h3>
                        <div className="flex items-center space-x-4 text-sm">
                          <span className="text-dark-400">{selectedIncident.id}</span>
                          <span className={`px-2 py-1 rounded-full text-xs font-medium border ${severityColors[selectedIncident.severity]}`}>
                            {selectedIncident.severity.toUpperCase()}
                          </span>
                          <span className={`px-2 py-1 rounded-full text-xs ${statusColors[selectedIncident.status]}`}>
                            {selectedIncident.status.toUpperCase()}
                          </span>
                        </div>
                      </div>
                      <select
                        value={selectedIncident.status}
                        onChange={(e) => handleUpdateIncidentStatus(selectedIncident.id, e.target.value as any)}
                        className="px-3 py-2 bg-dark-200 border border-dark-300 rounded-lg text-white text-sm focus:border-cyber-green focus:outline-none"
                      >
                        <option value="open">Open</option>
                        <option value="investigating">Investigating</option>
                        <option value="contained">Contained</option>
                        <option value="resolved">Resolved</option>
                        <option value="closed">Closed</option>
                      </select>
                    </div>

                    {/* Tabs */}
                    <div className="flex border-b border-dark-300 mb-6">
                      {[
                        { key: 'details', label: 'Details', icon: FileText },
                        { key: 'actions', label: 'Actions', icon: Zap },
                        { key: 'timeline', label: 'Timeline', icon: Clock }
                      ].map(({ key, label, icon: Icon }) => (
                        <button
                          key={key}
                          onClick={() => setActiveTab(key as any)}
                          className={`flex items-center space-x-2 px-4 py-3 text-sm font-medium transition-colors ${
                            activeTab === key
                              ? 'text-cyber-green border-b-2 border-cyber-green'
                              : 'text-dark-400 hover:text-white'
                          }`}
                        >
                          <Icon className="w-4 h-4" />
                          <span>{label}</span>
                        </button>
                      ))}
                    </div>

                    {/* Tab Content */}
                    <div className="space-y-6">
                      {activeTab === 'details' && (
                        <motion.div
                          initial={{ opacity: 0, y: 10 }}
                          animate={{ opacity: 1, y: 0 }}
                          className="space-y-4"
                        >
                          <div>
                            <label className="text-sm text-dark-400 block mb-1">Description</label>
                            <p className="text-white">{selectedIncident.description}</p>
                          </div>
                          
                          <div className="grid grid-cols-2 gap-4">
                            <div>
                              <label className="text-sm text-dark-400 block mb-1">Assigned To</label>
                              <p className="text-white">{selectedIncident.assigned_to}</p>
                            </div>
                            <div>
                              <label className="text-sm text-dark-400 block mb-1">Category</label>
                              <p className="text-white">{selectedIncident.category}</p>
                            </div>
                          </div>

                          <div>
                            <label className="text-sm text-dark-400 block mb-2">Affected Systems</label>
                            <div className="flex flex-wrap gap-2">
                              {selectedIncident.affected_systems.map((system, idx) => (
                                <span key={idx} className="px-2 py-1 bg-dark-200 text-white text-sm rounded">
                                  {system}
                                </span>
                              ))}
                            </div>
                          </div>

                          <div>
                            <label className="text-sm text-dark-400 block mb-2">Threat Indicators</label>
                            <div className="space-y-2">
                              {selectedIncident.threat_indicators.map((indicator, idx) => (
                                <div key={idx} className="px-3 py-2 bg-red-400/10 border border-red-400/20 rounded text-white font-mono text-sm">
                                  {indicator}
                                </div>
                              ))}
                            </div>
                          </div>
                        </motion.div>
                      )}

                      {activeTab === 'actions' && (
                        <motion.div
                          initial={{ opacity: 0, y: 10 }}
                          animate={{ opacity: 1, y: 0 }}
                          className="space-y-4"
                        >
                          {/* Add New Action */}
                          <div className="p-4 bg-dark-200 rounded-lg">
                            <h4 className="text-white font-medium mb-3">Add Response Action</h4>
                            <div className="flex space-x-2">
                              <select
                                value={newAction.type}
                                onChange={(e) => setNewAction(prev => ({ ...prev, type: e.target.value }))}
                                className="px-3 py-2 bg-dark-100 border border-dark-300 rounded text-white text-sm focus:border-cyber-green focus:outline-none"
                              >
                                <option value="scan">Scan</option>
                                <option value="isolate">Isolate</option>
                                <option value="block">Block</option>
                                <option value="notify">Notify</option>
                                <option value="escalate">Escalate</option>
                                <option value="document">Document</option>
                              </select>
                              <input
                                type="text"
                                placeholder="Action description..."
                                value={newAction.description}
                                onChange={(e) => setNewAction(prev => ({ ...prev, description: e.target.value }))}
                                className="flex-1 px-3 py-2 bg-dark-100 border border-dark-300 rounded text-white text-sm placeholder-dark-400 focus:border-cyber-green focus:outline-none"
                              />
                              <button
                                onClick={handleAddAction}
                                className="px-4 py-2 bg-cyber-green text-dark-50 rounded text-sm hover:bg-cyber-green/80 transition-colors"
                              >
                                Add
                              </button>
                            </div>
                          </div>

                          {/* Actions List */}
                          <div className="space-y-3">
                            {selectedIncident.actions.map((action) => {
                              const ActionIcon = actionIcons[action.type]
                              return (
                                <div key={action.id} className="p-4 border border-dark-300 rounded-lg">
                                  <div className="flex items-start justify-between mb-2">
                                    <div className="flex items-center space-x-3">
                                      <ActionIcon className="w-5 h-5 text-cyber-blue" />
                                      <div>
                                        <h5 className="text-white font-medium">{action.description}</h5>
                                        <p className="text-dark-400 text-sm">
                                          {action.type.charAt(0).toUpperCase() + action.type.slice(1)} • {action.user}
                                        </p>
                                      </div>
                                    </div>
                                    <span className={`px-2 py-1 rounded-full text-xs ${
                                      action.status === 'completed' ? 'bg-green-400/10 text-green-400' :
                                      action.status === 'failed' ? 'bg-red-400/10 text-red-400' :
                                      action.status === 'in_progress' ? 'bg-yellow-400/10 text-yellow-400' :
                                      'bg-blue-400/10 text-blue-400'
                                    }`}>
                                      {action.status.toUpperCase()}
                                    </span>
                                  </div>
                                  <p className="text-dark-400 text-xs">
                                    {new Date(action.timestamp).toLocaleString()}
                                  </p>
                                  {action.result && (
                                    <p className="text-dark-300 text-sm mt-2 p-2 bg-dark-300/20 rounded">
                                      {action.result}
                                    </p>
                                  )}
                                </div>
                              )
                            })}
                          </div>
                        </motion.div>
                      )}

                      {activeTab === 'timeline' && (
                        <motion.div
                          initial={{ opacity: 0, y: 10 }}
                          animate={{ opacity: 1, y: 0 }}
                          className="space-y-4"
                        >
                          <div className="space-y-4">
                            {selectedIncident.timeline.map((event, idx) => (
                              <div key={idx} className="flex space-x-4">
                                <div className="flex flex-col items-center">
                                  <div className="w-3 h-3 bg-cyber-green rounded-full"></div>
                                  {idx < selectedIncident.timeline.length - 1 && (
                                    <div className="w-px h-8 bg-dark-300 mt-2"></div>
                                  )}
                                </div>
                                <div className="flex-1 pb-4">
                                  <div className="flex items-center justify-between mb-1">
                                    <h5 className="text-white font-medium">{event.event}</h5>
                                    <span className="text-dark-400 text-xs">
                                      {new Date(event.timestamp).toLocaleString()}
                                    </span>
                                  </div>
                                  <p className="text-dark-400 text-sm">By {event.user}</p>
                                  {event.details && (
                                    <p className="text-dark-300 text-sm mt-1">{event.details}</p>
                                  )}
                                </div>
                              </div>
                            ))}
                          </div>
                        </motion.div>
                      )}
                    </div>
                  </motion.div>
                ) : (
                  <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="terminal-border rounded-lg p-6 bg-dark-100 text-center"
                  >
                    <AlertTriangle className="w-12 h-12 text-dark-400 mx-auto mb-4" />
                    <p className="text-dark-400">Select an incident to view details</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}