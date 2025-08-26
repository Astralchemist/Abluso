'use client'

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  Shield, 
  Activity, 
  AlertTriangle, 
  TrendingUp, 
  Eye, 
  Zap,
  Database,
  Terminal,
  Clock,
  CheckCircle,
  XCircle,
  Wifi,
  Brain,
  Target,
  Network,
  BarChart3,
  PlayCircle,
  FileSearch,
  Gauge,
  Users,
  Link
} from 'lucide-react'
import { ProtectedRoute } from '@/lib/auth'
import { apiClient } from '@/lib/api'
import { useWebSocket } from '@/lib/websocket-context'
import SOCLayout from '@/components/SOCLayout'
import toast from 'react-hot-toast'

interface DashboardStats {
  total_threats: number
  active_threats: number
  resolved_threats: number
  critical_alerts: number
  system_health: string
  detection_rate: number
  last_updated: string
}

interface RecentThreat {
  id: string
  title: string
  severity: string
  category: string
  status: string
  detected_at: string
}

interface DetectionEngine {
  name: string
  is_enabled: boolean
  status: string
  recent_detections: number
  last_detection: string | null
}

export default function Dashboard() {
  const [selectedThreat, setSelectedThreat] = useState<string | null>(null)
  const [dashboardStats, setDashboardStats] = useState<DashboardStats | null>(null)
  const [recentThreats, setRecentThreats] = useState<RecentThreat[]>([])
  const [detectionEngines, setDetectionEngines] = useState<DetectionEngine[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const { isConnected, connectionStatus, subscribe, unsubscribe } = useWebSocket()

  useEffect(() => {
    loadDashboardData()
  }, [])

  // Set up WebSocket event listeners
  useEffect(() => {
    const handleNewThreat = (data: any) => {
      // Refresh dashboard data when new threat is detected
      loadDashboardData()
    }

    const handleEngineStatusChange = (data: any) => {
      // Update specific engine status
      setDetectionEngines(prev => 
        prev.map(engine => 
          engine.name === data.name 
            ? { ...engine, status: data.status, is_enabled: data.is_enabled }
            : engine
        )
      )
    }

    const handleSystemAlert = (data: any) => {
      // Refresh system health data
      if (data.type === 'system_health' || data.type === 'engine_status') {
        loadDashboardData()
      }
    }

    // Subscribe to WebSocket events
    subscribe('new_threat', handleNewThreat)
    subscribe('engine_status', handleEngineStatusChange)
    subscribe('system_alert', handleSystemAlert)

    return () => {
      // Cleanup subscriptions
      unsubscribe('new_threat', handleNewThreat)
      unsubscribe('engine_status', handleEngineStatusChange)
      unsubscribe('system_alert', handleSystemAlert)
    }
  }, [subscribe, unsubscribe])

  const loadDashboardData = async () => {
    try {
      setLoading(true)
      setError(null)

      // Load dashboard overview data
      const [statsResponse, threatsResponse, enginesResponse] = await Promise.all([
        apiClient.getDashboardOverview(),
        apiClient.getRecentThreats(4),
        apiClient.getActiveDetections()
      ])

      setDashboardStats(statsResponse)
      setRecentThreats(threatsResponse)
      setDetectionEngines(enginesResponse)
    } catch (err) {
      console.error('Failed to load dashboard data:', err)
      setError('Failed to load dashboard data')
      toast.error('Failed to load dashboard data')
    } finally {
      setLoading(false)
    }
  }

  const formatTimeAgo = (dateString: string) => {
    const date = new Date(dateString)
    const now = new Date()
    const diffInMinutes = Math.floor((now.getTime() - date.getTime()) / (1000 * 60))
    
    if (diffInMinutes < 1) return 'just now'
    if (diffInMinutes < 60) return `${diffInMinutes} minutes ago`
    if (diffInMinutes < 1440) return `${Math.floor(diffInMinutes / 60)} hours ago`
    return `${Math.floor(diffInMinutes / 1440)} days ago`
  }

  return (
    <ProtectedRoute>
      <SOCLayout currentPath="/dashboard">
        {/* Hero Section - Real-Time Threat Pulse */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <div className="soc-card p-6">
            <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
              <div className="lg:col-span-2">
                <div className="flex items-center space-x-3 mb-4">
                  <AlertTriangle className="w-8 h-8 text-alert-critical pulse-animation" />
                  <div>
                    <h1 className="text-2xl font-bold text-primary-frost">ACTIVE THREATS</h1>
                    <p className="text-primary-steel">Real-time threat operations center</p>
                  </div>
                </div>
                
                <div className="grid grid-cols-3 gap-4 text-center">
                  <div className="p-4 rounded-lg bg-alert-critical/10 border border-alert-critical/20">
                    <div className="text-3xl font-bold text-alert-critical mb-1">
                      {dashboardStats?.critical_alerts || 3}
                    </div>
                    <div className="text-xs text-alert-critical font-bold">CRITICAL</div>
                  </div>
                  <div className="p-4 rounded-lg bg-alert-high/10 border border-alert-high/20">
                    <div className="text-3xl font-bold text-alert-high mb-1">
                      {dashboardStats ? Math.floor(dashboardStats.active_threats * 0.4) : 7}
                    </div>
                    <div className="text-xs text-alert-high font-bold">HIGH</div>
                  </div>
                  <div className="p-4 rounded-lg bg-alert-medium/10 border border-alert-medium/20">
                    <div className="text-3xl font-bold text-alert-medium mb-1">
                      {dashboardStats ? Math.floor(dashboardStats.active_threats * 0.6) : 12}
                    </div>
                    <div className="text-xs text-alert-medium font-bold">MEDIUM</div>
                  </div>
                </div>
              </div>
              
              <div className="lg:col-span-2 space-y-4">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Clock className="w-5 h-5 text-accent-quantum" />
                    <span className="text-primary-frost">Avg Response: <strong>4.2min</strong></span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <TrendingUp className="w-5 h-5 text-accent-quantum" />
                    <span className="text-primary-frost">Efficiency: <strong className="text-accent-quantum">+23%</strong></span>
                  </div>
                </div>
                
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <Brain className="w-5 h-5 text-accent-neural" />
                    <span className="text-primary-frost">AI Confidence: <strong className="text-accent-neural">94%</strong></span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Target className="w-5 h-5 text-accent-quantum" />
                    <span className="text-primary-frost">False Positive: <strong className="text-accent-quantum">2%</strong></span>
                  </div>
                </div>
                
                <div className="mt-4 p-3 bg-midnight-graphite rounded-lg">
                  <div className="text-xs text-primary-steel mb-2">SYSTEM PULSE</div>
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-primary-frost">All Systems Operational</span>
                    <div className="w-2 h-2 bg-accent-quantum rounded-full pulse-animation"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </motion.div>

        {/* Main Workspace - Bento Grid Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-6 mb-8">
          {/* Row 1: Critical Operations (60% width) */}
          <div className="lg:col-span-2">
            {/* Priority Queue */}
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.1 }}
              className="soc-card p-6 h-full"
            >
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center space-x-3">
                  <div className="w-3 h-3 bg-alert-critical rounded-full pulse-animation"></div>
                  <h2 className="text-lg font-bold text-primary-frost">PRIORITY QUEUE</h2>
                </div>
                <span className="text-xs font-mono text-accent-quantum">LIVE</span>
              </div>

              <div className="space-y-4">
                {loading ? (
                  [...Array(3)].map((_, i) => (
                    <div key={i} className="p-4 rounded-lg bg-midnight-graphite animate-pulse">
                      <div className="flex items-center space-x-3">
                        <div className="w-3 h-3 rounded-full bg-alert-critical"></div>
                        <div>
                          <div className="h-4 w-32 bg-midnight-slate rounded mb-2"></div>
                          <div className="h-3 w-24 bg-midnight-slate rounded"></div>
                        </div>
                      </div>
                    </div>
                  ))
                ) : recentThreats.length > 0 ? (
                  recentThreats.slice(0, 3).map((threat, index) => (
                    <motion.div
                      key={threat.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.1 + index * 0.1 }}
                      className={`p-4 rounded-lg border cursor-pointer transition-all hover-glow ${
                        threat.severity === 'critical' 
                          ? 'border-alert-critical/30 bg-alert-critical/5' 
                          : threat.severity === 'high'
                          ? 'border-alert-high/30 bg-alert-high/5'
                          : 'border-alert-medium/30 bg-alert-medium/5'
                      }`}
                      onClick={() => setSelectedThreat(selectedThreat === threat.id ? null : threat.id)}
                    >
                      <div className="flex items-center space-x-3">
                        <div className={`w-3 h-3 rounded-full ${
                          threat.severity === 'critical' ? 'bg-alert-critical' :
                          threat.severity === 'high' ? 'bg-alert-high' : 'bg-alert-medium'
                        } pulse-animation`}></div>
                        <div className="flex-1">
                          <h3 className="font-bold text-primary-frost text-sm">{threat.title}</h3>
                          <p className="text-xs text-primary-steel">{formatTimeAgo(threat.detected_at)}</p>
                        </div>
                      </div>
                    </motion.div>
                  ))
                ) : (
                  <div className="text-center text-primary-steel py-8">
                    <Shield className="w-12 h-12 mx-auto mb-2 opacity-50" />
                    <p>No active threats detected</p>
                  </div>
                )}

                <button className="w-full mt-4 p-3 border border-primary-arctic text-primary-arctic rounded-lg hover:bg-primary-arctic hover:text-midnight-charcoal transition-colors font-medium">
                  View All Threats →
                </button>
              </div>
            </motion.div>
          </div>

          <div className="lg:col-span-2">
            {/* Investigation Panel */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2 }}
              className="soc-card p-6 h-full"
            >
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center space-x-3">
                  <FileSearch className="w-6 h-6 text-accent-quantum" />
                  <h2 className="text-lg font-bold text-primary-frost">INVESTIGATION</h2>
                </div>
                <div className="text-xs font-mono text-primary-steel">Attack Chain</div>
              </div>

              {selectedThreat && recentThreats.find(t => t.id === selectedThreat) ? (
                <div className="space-y-4">
                  <div className="p-4 bg-midnight-graphite rounded-lg">
                    <h3 className="font-bold text-primary-frost mb-2">Evidence Chain:</h3>
                    <ul className="space-y-2 text-sm text-primary-steel">
                      <li className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-accent-quantum rounded-full"></div>
                        <span>Process Tree Analysis</span>
                      </li>
                      <li className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-accent-quantum rounded-full"></div>
                        <span>Network Connections</span>
                      </li>
                      <li className="flex items-center space-x-2">
                        <div className="w-2 h-2 bg-accent-quantum rounded-full"></div>
                        <span>Memory Artifacts</span>
                      </li>
                    </ul>
                  </div>

                  <div className="grid grid-cols-2 gap-3">
                    <button className="p-3 bg-alert-critical text-white rounded-lg hover:bg-alert-critical/80 transition-colors font-medium text-sm">
                      🛡️ Quarantine
                    </button>
                    <button className="p-3 bg-accent-neural text-white rounded-lg hover:bg-accent-neural/80 transition-colors font-medium text-sm">
                      🔍 Deep Scan
                    </button>
                  </div>
                </div>
              ) : (
                <div className="text-center text-primary-steel py-8">
                  <Target className="w-12 h-12 mx-auto mb-2 opacity-50" />
                  <p>Select a threat to begin investigation</p>
                </div>
              )}
            </motion.div>
          </div>

          {/* Row 2: Intelligence & Analytics (40% width) */}
          <div className="lg:col-span-1">
            {/* System Pulse */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="soc-card p-6 mb-6"
            >
              <div className="flex items-center space-x-3 mb-4">
                <Activity className="w-6 h-6 text-accent-quantum" />
                <h2 className="text-lg font-bold text-primary-frost">SYSTEM PULSE</h2>
              </div>

              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-primary-frost">All Systems</span>
                  <div className="flex items-center space-x-2">
                    <span className="text-sm font-bold text-accent-quantum">Operational</span>
                    <div className="w-2 h-2 bg-accent-quantum rounded-full pulse-animation"></div>
                  </div>
                </div>

                <div className="space-y-3">
                  <div className="flex items-center justify-between text-sm">
                    <span className="text-primary-steel">Load</span>
                    <span className="text-primary-frost font-mono">23%</span>
                  </div>
                  <div className="w-full bg-midnight-slate rounded-full h-2">
                    <div className="bg-accent-quantum h-2 rounded-full" style={{width: '23%'}}></div>
                  </div>
                </div>

                <div className="pt-3 border-t border-primary-frost/10">
                  <div className="text-xs text-primary-steel mb-2">CONNECTORS</div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-primary-frost">Online</span>
                    <span className="text-sm font-bold text-accent-quantum">12/12</span>
                  </div>
                </div>
              </div>
            </motion.div>

            {/* Detection Engines */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 }}
              className="soc-card p-6"
            >
              <div className="flex items-center space-x-3 mb-4">
                <Shield className="w-6 h-6 text-primary-arctic" />
                <h2 className="text-lg font-bold text-primary-frost">ENGINES</h2>
              </div>

              <div className="space-y-3">
                {loading ? (
                  [...Array(4)].map((_, i) => (
                    <div key={i} className="flex items-center justify-between p-2 rounded bg-midnight-graphite animate-pulse">
                      <div className="flex items-center space-x-2">
                        <div className="w-2 h-2 rounded-full bg-midnight-slate"></div>
                        <div className="h-3 w-20 bg-midnight-slate rounded"></div>
                      </div>
                      <div className="h-3 w-12 bg-midnight-slate rounded"></div>
                    </div>
                  ))
                ) : detectionEngines.length > 0 ? (
                  detectionEngines.slice(0, 5).map((engine, index) => (
                    <div key={index} className="flex items-center justify-between p-2 rounded hover:bg-midnight-graphite transition-colors">
                      <div className="flex items-center space-x-2">
                        <div className={`w-2 h-2 rounded-full ${
                          engine.is_enabled && engine.status === 'online' ? 'bg-accent-quantum pulse-animation' :
                          engine.status === 'maintenance' ? 'bg-accent-plasma' : 'bg-alert-critical'
                        }`}></div>
                        <span className="text-sm text-primary-frost">{engine.name}</span>
                      </div>
                      <span className="text-xs font-mono text-primary-steel">
                        {engine.recent_detections > 0 ? engine.recent_detections : '—'}
                      </span>
                    </div>
                  ))
                ) : (
                  <div className="text-center text-primary-steel py-4">
                    <Database className="w-8 h-8 mx-auto mb-2 opacity-50" />
                    <p className="text-xs">No engines configured</p>
                  </div>
                )}
              </div>
            </motion.div>
          </div>
        </div>

        {/* Row 2: Intelligence Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* AI Insights */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
            className="soc-card p-6"
          >
            <div className="flex items-center space-x-3 mb-4">
              <Brain className="w-6 h-6 text-accent-neural" />
              <h2 className="text-lg font-bold text-primary-frost">AI INSIGHTS</h2>
            </div>

            <div className="space-y-4">
              <div className="p-4 bg-accent-neural/10 rounded-lg border border-accent-neural/20">
                <div className="flex items-center space-x-2 mb-2">
                  <div className="w-2 h-2 bg-accent-neural rounded-full pulse-animation"></div>
                  <span className="text-sm font-bold text-accent-neural">Behavioral Anomaly</span>
                </div>
                <p className="text-xs text-primary-frost mb-2">
                  Unusual process spawning detected in critical system
                </p>
                <div className="flex items-center justify-between">
                  <span className="text-xs text-primary-steel">Confidence</span>
                  <span className="text-sm font-bold text-accent-neural">87%</span>
                </div>
              </div>

              <button className="w-full p-3 bg-accent-neural text-white rounded-lg hover:bg-accent-neural/80 transition-colors font-medium">
                View Details →
              </button>
            </div>
          </motion.div>

          {/* MITRE ATT&CK Mapping */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
            className="soc-card p-6"
          >
            <div className="flex items-center space-x-3 mb-4">
              <Target className="w-6 h-6 text-primary-arctic" />
              <h2 className="text-lg font-bold text-primary-frost">MITRE MAPPING</h2>
            </div>

            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div className="p-2 rounded bg-alert-critical/10 border border-alert-critical/20 text-center">
                  <div className="text-alert-critical font-bold">T1055</div>
                  <div className="text-primary-steel">Process Injection</div>
                </div>
                <div className="p-2 rounded bg-alert-high/10 border border-alert-high/20 text-center">
                  <div className="text-alert-high font-bold">T1543</div>
                  <div className="text-primary-steel">Service Creation</div>
                </div>
              </div>

              <button className="w-full p-3 border border-primary-arctic text-primary-arctic rounded-lg hover:bg-primary-arctic hover:text-midnight-charcoal transition-colors font-medium">
                View Attack Map →
              </button>
            </div>
          </motion.div>

          {/* Performance Metrics */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.7 }}
            className="soc-card p-6"
          >
            <div className="flex items-center space-x-3 mb-4">
              <BarChart3 className="w-6 h-6 text-accent-quantum" />
              <h2 className="text-lg font-bold text-primary-frost">ANALYTICS</h2>
            </div>

            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm text-primary-steel">Detection Rate</span>
                <span className="text-lg font-bold text-accent-quantum">
                  {dashboardStats?.detection_rate?.toFixed(1) || '94.2'}%
                </span>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-sm text-primary-steel">Avg Response Time</span>
                <span className="text-lg font-bold text-primary-frost">4.2min</span>
              </div>

              <div className="pt-3 border-t border-primary-frost/10">
                <div className="flex items-center justify-between text-sm">
                  <span className="text-primary-steel">This Month</span>
                  <span className="text-accent-quantum font-bold">+23% faster</span>
                </div>
              </div>

              <button className="w-full p-3 border border-accent-quantum text-accent-quantum rounded-lg hover:bg-accent-quantum hover:text-midnight-charcoal transition-colors font-medium">
                Full Report →
              </button>
            </div>
          </motion.div>
        </div>
      </SOCLayout>
    </ProtectedRoute>
  )
}