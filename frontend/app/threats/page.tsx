'use client'

import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  AlertTriangle, 
  Shield, 
  Eye, 
  Search, 
  Filter, 
  Download, 
  Play,
  Pause,
  RefreshCw,
  ExternalLink,
  ChevronDown,
  Clock,
  CheckCircle,
  XCircle,
  AlertCircle
} from 'lucide-react'
import Navbar from '@/components/Navbar'
import { apiClient, ThreatDetection } from '@/lib/api'
import { useWebSocket } from '@/lib/websocket-context'
import { ProtectedRoute } from '@/lib/auth'
import toast from 'react-hot-toast'

const severityColors = {
  low: 'text-blue-400 bg-blue-400/10 border-blue-400/20',
  medium: 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20',
  high: 'text-orange-400 bg-orange-400/10 border-orange-400/20',
  critical: 'text-red-400 bg-red-400/10 border-red-400/20'
}

const statusIcons = {
  active: AlertTriangle,
  investigating: Eye,
  resolved: CheckCircle,
  false_positive: XCircle
}

const statusColors = {
  active: 'text-red-400',
  investigating: 'text-yellow-400',
  resolved: 'text-green-400',
  false_positive: 'text-gray-400'
}

export default function ThreatsPage() {
  const [threats, setThreats] = useState<ThreatDetection[]>([])
  const [filteredThreats, setFilteredThreats] = useState<ThreatDetection[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedThreat, setSelectedThreat] = useState<ThreatDetection | null>(null)
  const [filters, setFilters] = useState({
    severity: '',
    status: '',
    engine: '',
    search: ''
  })
  const [sortBy, setSortBy] = useState<'detected_at' | 'severity' | 'confidence'>('detected_at')
  const [isRealtime, setIsRealtime] = useState(true)
  
  const { subscribe, unsubscribe } = useWebSocket()

  // Load initial threats
  useEffect(() => {
    const loadThreats = async () => {
      try {
        const response = await apiClient.getThreats({ limit: 100 })
        setThreats(response.items)
        setLoading(false)
      } catch (error) {
        console.error('Failed to load threats:', error)
        setLoading(false)
      }
    }

    loadThreats()
  }, [])

  // Handle real-time threat updates
  useEffect(() => {
    const handleNewThreat = (data: any) => {
      if (isRealtime) {
        setThreats(prev => {
          const exists = prev.find(t => t.id === data.id)
          if (exists) {
            return prev.map(t => t.id === data.id ? data : t)
          }
          return [data, ...prev]
        })
        toast.success(`New ${data.severity} threat detected: ${data.type}`, { icon: '🚨' })
      }
    }

    const handleThreatUpdate = (data: any) => {
      setThreats(prev => 
        prev.map(threat => 
          threat.id === data.threat_id 
            ? { ...threat, status: data.status, resolved_at: data.resolved_at }
            : threat
        )
      )
    }

    subscribe('new_threat', handleNewThreat)
    subscribe('threat_update', handleThreatUpdate)

    return () => {
      unsubscribe('new_threat', handleNewThreat)
      unsubscribe('threat_update', handleThreatUpdate)
    }
  }, [isRealtime, subscribe, unsubscribe])

  // Apply filters and sorting
  useEffect(() => {
    let filtered = [...threats]

    // Apply filters
    if (filters.severity) {
      filtered = filtered.filter(t => t.severity === filters.severity)
    }
    if (filters.status) {
      filtered = filtered.filter(t => t.status === filters.status)
    }
    if (filters.engine) {
      filtered = filtered.filter(t => t.detection_engine.includes(filters.engine))
    }
    if (filters.search) {
      const search = filters.search.toLowerCase()
      filtered = filtered.filter(t => 
        t.description.toLowerCase().includes(search) ||
        t.type.toLowerCase().includes(search) ||
        t.source_ip?.toLowerCase().includes(search) ||
        t.target_system?.toLowerCase().includes(search)
      )
    }

    // Apply sorting
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'severity':
          const severityOrder = { critical: 4, high: 3, medium: 2, low: 1 }
          return severityOrder[b.severity] - severityOrder[a.severity]
        case 'confidence':
          return b.confidence - a.confidence
        case 'detected_at':
        default:
          return new Date(b.detected_at).getTime() - new Date(a.detected_at).getTime()
      }
    })

    setFilteredThreats(filtered)
  }, [threats, filters, sortBy])

  const handleUpdateStatus = async (threatId: string, newStatus: string) => {
    try {
      await apiClient.updateThreatStatus(threatId, newStatus)
      setThreats(prev => prev.map(t => 
        t.id === threatId ? { ...t, status: newStatus as any } : t
      ))
      if (selectedThreat?.id === threatId) {
        setSelectedThreat(prev => prev ? { ...prev, status: newStatus as any } : null)
      }
      toast.success(`Threat status updated to ${newStatus}`)
    } catch (error) {
      console.error('Failed to update threat status:', error)
      toast.error('Failed to update threat status')
    }
  }

  const exportThreats = () => {
    const csv = [
      'ID,Type,Severity,Confidence,Status,Description,Source IP,Target System,Detection Engine,Detected At',
      ...filteredThreats.map(t => [
        t.id,
        t.type,
        t.severity,
        t.confidence,
        t.status,
        `"${t.description.replace(/"/g, '""')}"`,
        t.source_ip || '',
        t.target_system || '',
        t.detection_engine,
        t.detected_at
      ].join(','))
    ].join('\n')

    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `threats_${new Date().toISOString().split('T')[0]}.csv`
    a.click()
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-dark-50 flex items-center justify-center">
        <div className="flex items-center space-x-2">
          <RefreshCw className="w-6 h-6 text-cyber-green animate-spin" />
          <span className="text-white">Loading threats...</span>
        </div>
      </div>
    )
  }

  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-dark-50">
        <Navbar />
      
      <div className="pt-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="flex items-center justify-between mb-8">
            <div>
              <h1 className="text-3xl font-bold text-white mb-2">Threat Detection Center</h1>
              <p className="text-dark-500">Real-time monitoring and analysis of security threats</p>
            </div>
            <div className="flex items-center space-x-4">
              <button
                onClick={() => setIsRealtime(!isRealtime)}
                className={`flex items-center space-x-2 px-4 py-2 rounded-lg border transition-colors ${
                  isRealtime 
                    ? 'border-cyber-green text-cyber-green bg-cyber-green/10' 
                    : 'border-dark-300 text-dark-400 hover:border-cyber-green/50'
                }`}
              >
                {isRealtime ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
                <span>{isRealtime ? 'Live' : 'Paused'}</span>
              </button>
              <button
                onClick={exportThreats}
                className="flex items-center space-x-2 px-4 py-2 rounded-lg border border-dark-300 text-dark-400 hover:border-cyber-green/50 hover:text-cyber-green transition-colors"
              >
                <Download className="w-4 h-4" />
                <span>Export</span>
              </button>
            </div>
          </div>

          {/* Filters */}
          <div className="grid grid-cols-1 md:grid-cols-5 gap-4 mb-6">
            <div className="relative">
              <Search className="absolute left-3 top-3 w-4 h-4 text-dark-400" />
              <input
                type="text"
                placeholder="Search threats..."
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
              <option value="active">Active</option>
              <option value="investigating">Investigating</option>
              <option value="resolved">Resolved</option>
              <option value="false_positive">False Positive</option>
            </select>
            <select
              value={filters.engine}
              onChange={(e) => setFilters(prev => ({ ...prev, engine: e.target.value }))}
              className="px-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
            >
              <option value="">All Engines</option>
              <option value="jit">JIT Detection</option>
              <option value="kernel">Kernel Monitor</option>
              <option value="persistence">Persistence Hunter</option>
              <option value="gpu">GPU Security</option>
              <option value="lotl">LOTL Detection</option>
            </select>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="px-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
            >
              <option value="detected_at">Latest First</option>
              <option value="severity">Severity</option>
              <option value="confidence">Confidence</option>
            </select>
          </div>

          {/* Threats List */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
            <div className="xl:col-span-2">
              <div className="terminal-border rounded-lg p-6 bg-dark-100">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="text-xl font-semibold text-white">
                    Threats ({filteredThreats.length})
                  </h2>
                  {isRealtime && (
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-cyber-green rounded-full animate-pulse"></div>
                      <span className="text-cyber-green text-sm font-mono">LIVE</span>
                    </div>
                  )}
                </div>

                <div className="space-y-4 max-h-[600px] overflow-y-auto">
                  <AnimatePresence>
                    {filteredThreats.map((threat, index) => {
                      const StatusIcon = statusIcons[threat.status]
                      return (
                        <motion.div
                          key={threat.id}
                          initial={{ opacity: 0, y: 20 }}
                          animate={{ opacity: 1, y: 0 }}
                          exit={{ opacity: 0, y: -20 }}
                          transition={{ delay: index * 0.05 }}
                          className={`p-4 rounded-lg border cursor-pointer transition-all duration-300 ${
                            selectedThreat?.id === threat.id 
                              ? 'border-cyber-green bg-dark-50 cyber-glow' 
                              : 'border-dark-300 bg-dark-200 hover:border-cyber-green/50'
                          }`}
                          onClick={() => setSelectedThreat(threat)}
                        >
                          <div className="flex items-center justify-between mb-2">
                            <div className="flex items-center space-x-3">
                              <StatusIcon className={`w-5 h-5 ${statusColors[threat.status]}`} />
                              <span className="text-white font-medium">{threat.type}</span>
                              <span className={`px-2 py-1 rounded-full text-xs font-medium border ${severityColors[threat.severity]}`}>
                                {threat.severity.toUpperCase()}
                              </span>
                            </div>
                            <span className="text-dark-400 text-sm font-mono">
                              {Math.round(threat.confidence * 100)}%
                            </span>
                          </div>
                          <p className="text-dark-300 text-sm mb-2 line-clamp-2">{threat.description}</p>
                          <div className="flex items-center justify-between text-xs text-dark-400">
                            <span>{threat.detection_engine}</span>
                            <span>{new Date(threat.detected_at).toLocaleString()}</span>
                          </div>
                        </motion.div>
                      )
                    })}
                  </AnimatePresence>
                  
                  {filteredThreats.length === 0 && (
                    <div className="text-center py-8">
                      <Shield className="w-12 h-12 text-dark-400 mx-auto mb-4" />
                      <p className="text-dark-400">No threats found matching your criteria</p>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* Threat Details */}
            <div>
              <AnimatePresence mode="wait">
                {selectedThreat ? (
                  <motion.div
                    key={selectedThreat.id}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -20 }}
                    className="terminal-border rounded-lg p-6 bg-dark-100"
                  >
                    <div className="flex items-center justify-between mb-4">
                      <h3 className="text-lg font-semibold text-white">Threat Details</h3>
                      <ExternalLink className="w-4 h-4 text-dark-400 cursor-pointer hover:text-cyber-green" />
                    </div>

                    <div className="space-y-4">
                      <div>
                        <label className="text-sm text-dark-400">Type</label>
                        <p className="text-white font-medium">{selectedThreat.type}</p>
                      </div>

                      <div>
                        <label className="text-sm text-dark-400">Description</label>
                        <p className="text-white">{selectedThreat.description}</p>
                      </div>

                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="text-sm text-dark-400">Severity</label>
                          <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium border ${severityColors[selectedThreat.severity]}`}>
                            {selectedThreat.severity.toUpperCase()}
                          </span>
                        </div>
                        <div>
                          <label className="text-sm text-dark-400">Confidence</label>
                          <p className="text-white font-mono">{Math.round(selectedThreat.confidence * 100)}%</p>
                        </div>
                      </div>

                      {selectedThreat.source_ip && (
                        <div>
                          <label className="text-sm text-dark-400">Source IP</label>
                          <p className="text-white font-mono">{selectedThreat.source_ip}</p>
                        </div>
                      )}

                      {selectedThreat.target_system && (
                        <div>
                          <label className="text-sm text-dark-400">Target System</label>
                          <p className="text-white">{selectedThreat.target_system}</p>
                        </div>
                      )}

                      <div>
                        <label className="text-sm text-dark-400">Detection Engine</label>
                        <p className="text-white">{selectedThreat.detection_engine}</p>
                      </div>

                      <div>
                        <label className="text-sm text-dark-400">Detected At</label>
                        <p className="text-white font-mono">{new Date(selectedThreat.detected_at).toLocaleString()}</p>
                      </div>

                      <div>
                        <label className="text-sm text-dark-400 block mb-2">Status</label>
                        <select
                          value={selectedThreat.status}
                          onChange={(e) => handleUpdateStatus(selectedThreat.id, e.target.value)}
                          className="w-full px-3 py-2 bg-dark-200 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
                        >
                          <option value="active">Active</option>
                          <option value="investigating">Investigating</option>
                          <option value="resolved">Resolved</option>
                          <option value="false_positive">False Positive</option>
                        </select>
                      </div>

                      {selectedThreat.metadata && Object.keys(selectedThreat.metadata).length > 0 && (
                        <div>
                          <label className="text-sm text-dark-400 block mb-2">Metadata</label>
                          <div className="bg-dark-200 rounded-lg p-3">
                            <pre className="text-xs text-dark-300 overflow-auto">
                              {JSON.stringify(selectedThreat.metadata, null, 2)}
                            </pre>
                          </div>
                        </div>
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
                    <p className="text-dark-400">Select a threat to view details</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>
      </div>
      </div>
    </ProtectedRoute>
  )
}