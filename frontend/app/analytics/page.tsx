'use client'

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  BarChart, 
  Bar, 
  LineChart, 
  Line, 
  PieChart, 
  Pie, 
  Cell,
  AreaChart,
  Area,
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar
} from 'recharts'
import { 
  TrendingUp, 
  TrendingDown, 
  Activity, 
  Shield, 
  AlertTriangle,
  Clock,
  Target,
  Zap,
  Database,
  Calendar,
  Download,
  RefreshCw
} from 'lucide-react'
import Navbar from '@/components/Navbar'

// Mock data for sophisticated analytics
const threatTrendData = [
  { date: '2024-01-01', critical: 8, high: 15, medium: 32, low: 45, total: 100 },
  { date: '2024-01-02', critical: 12, high: 18, medium: 28, low: 42, total: 100 },
  { date: '2024-01-03', critical: 6, high: 22, medium: 35, low: 37, total: 100 },
  { date: '2024-01-04', critical: 15, high: 25, medium: 30, low: 30, total: 100 },
  { date: '2024-01-05', critical: 9, high: 19, medium: 33, low: 39, total: 100 },
  { date: '2024-01-06', critical: 11, high: 21, medium: 31, low: 37, total: 100 },
  { date: '2024-01-07', critical: 7, high: 17, medium: 36, low: 40, total: 100 }
]

const detectionEnginePerformance = [
  { name: 'JIT Detection', detected: 45, accuracy: 98.5, falsePositives: 1.5, responseTime: 0.8 },
  { name: 'Kernel Monitor', detected: 32, accuracy: 99.2, falsePositives: 0.8, responseTime: 1.2 },
  { name: 'Persistence Hunter', detected: 28, accuracy: 97.8, falsePositives: 2.2, responseTime: 2.1 },
  { name: 'GPU Security', detected: 18, accuracy: 96.5, falsePositives: 3.5, responseTime: 1.5 },
  { name: 'LOTL Detection', detected: 23, accuracy: 98.1, falsePositives: 1.9, responseTime: 0.9 }
]

const attackVectorDistribution = [
  { name: 'Browser Exploits', value: 35, color: '#00ff88' },
  { name: 'Kernel Attacks', value: 28, color: '#ff7b00' },
  { name: 'Persistence Mechanisms', value: 22, color: '#00d9ff' },
  { name: 'Living off the Land', value: 15, color: '#a855f7' }
]

const systemMetrics = [
  { time: '00:00', cpu: 45, memory: 62, disk: 38, network: 28 },
  { time: '04:00', cpu: 52, memory: 68, disk: 42, network: 35 },
  { time: '08:00', cpu: 68, memory: 75, disk: 48, network: 58 },
  { time: '12:00', cpu: 72, memory: 78, disk: 52, network: 62 },
  { time: '16:00', cpu: 65, memory: 72, disk: 46, network: 45 },
  { time: '20:00', cpu: 58, memory: 65, disk: 41, network: 38 }
]

const threatRadarData = [
  { subject: 'Malware', A: 120, B: 110, fullMark: 150 },
  { subject: 'Phishing', A: 98, B: 130, fullMark: 150 },
  { subject: 'Exploit Kits', A: 86, B: 130, fullMark: 150 },
  { subject: 'Ransomware', A: 99, B: 100, fullMark: 150 },
  { subject: 'APT', A: 85, B: 90, fullMark: 150 },
  { subject: 'Zero-day', A: 65, B: 85, fullMark: 150 }
]

const incidentResponseMetrics = [
  { category: 'Detection Time', current: 2.3, target: 1.5, unit: 'minutes' },
  { category: 'Response Time', current: 8.7, target: 5.0, unit: 'minutes' },
  { category: 'Containment Time', current: 15.2, target: 10.0, unit: 'minutes' },
  { category: 'Recovery Time', current: 45.8, target: 30.0, unit: 'minutes' }
]

export default function AnalyticsPage() {
  const [loading, setLoading] = useState(true)
  const [timeRange, setTimeRange] = useState('7d')
  const [selectedMetric, setSelectedMetric] = useState('threats')

  useEffect(() => {
    // Simulate loading
    const timer = setTimeout(() => setLoading(false), 1000)
    return () => clearTimeout(timer)
  }, [])

  const exportReport = () => {
    // Mock export functionality
    const reportData = {
      generated_at: new Date().toISOString(),
      time_range: timeRange,
      summary: {
        total_threats: 1847,
        critical_threats: 23,
        detection_rate: 98.2,
        false_positive_rate: 1.8
      },
      trends: threatTrendData,
      engine_performance: detectionEnginePerformance,
      attack_vectors: attackVectorDistribution
    }

    const blob = new Blob([JSON.stringify(reportData, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `security_analytics_${new Date().toISOString().split('T')[0]}.json`
    a.click()
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-dark-50 flex items-center justify-center">
        <div className="flex items-center space-x-2">
          <RefreshCw className="w-6 h-6 text-cyber-green animate-spin" />
          <span className="text-white">Loading analytics...</span>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-dark-50">
      <Navbar />
      
      <div className="pt-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          {/* Header */}
          <div className="flex items-center justify-between mb-8">
            <div>
              <h1 className="text-3xl font-bold text-white mb-2">Security Analytics</h1>
              <p className="text-dark-500">Advanced threat intelligence and system performance insights</p>
            </div>
            <div className="flex items-center space-x-4">
              <select
                value={timeRange}
                onChange={(e) => setTimeRange(e.target.value)}
                className="px-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
              >
                <option value="24h">Last 24 Hours</option>
                <option value="7d">Last 7 Days</option>
                <option value="30d">Last 30 Days</option>
                <option value="90d">Last 90 Days</option>
              </select>
              <button
                onClick={exportReport}
                className="flex items-center space-x-2 px-4 py-2 bg-cyber-green text-dark-50 rounded-lg hover:bg-cyber-green/80 transition-colors"
              >
                <Download className="w-4 h-4" />
                <span>Export Report</span>
              </button>
            </div>
          </div>

          {/* Key Metrics */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div className="terminal-border rounded-lg p-6 bg-dark-100">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-dark-400 text-sm">Threat Detection Rate</p>
                  <p className="text-2xl font-bold text-white font-mono">98.2%</p>
                  <div className="flex items-center space-x-1 text-green-400 text-sm">
                    <TrendingUp className="w-3 h-3" />
                    <span>+2.1%</span>
                  </div>
                </div>
                <Target className="w-8 h-8 text-cyber-green" />
              </div>
            </div>
            <div className="terminal-border rounded-lg p-6 bg-dark-100">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-dark-400 text-sm">Avg Response Time</p>
                  <p className="text-2xl font-bold text-white font-mono">2.3m</p>
                  <div className="flex items-center space-x-1 text-green-400 text-sm">
                    <TrendingDown className="w-3 h-3" />
                    <span>-15s</span>
                  </div>
                </div>
                <Clock className="w-8 h-8 text-cyber-blue" />
              </div>
            </div>
            <div className="terminal-border rounded-lg p-6 bg-dark-100">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-dark-400 text-sm">False Positive Rate</p>
                  <p className="text-2xl font-bold text-white font-mono">1.8%</p>
                  <div className="flex items-center space-x-1 text-green-400 text-sm">
                    <TrendingDown className="w-3 h-3" />
                    <span>-0.3%</span>
                  </div>
                </div>
                <AlertTriangle className="w-8 h-8 text-cyber-orange" />
              </div>
            </div>
            <div className="terminal-border rounded-lg p-6 bg-dark-100">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-dark-400 text-sm">System Health</p>
                  <p className="text-2xl font-bold text-white font-mono">97.5%</p>
                  <div className="flex items-center space-x-1 text-green-400 text-sm">
                    <TrendingUp className="w-3 h-3" />
                    <span>+1.2%</span>
                  </div>
                </div>
                <Activity className="w-8 h-8 text-cyber-green" />
              </div>
            </div>
          </div>

          {/* Charts Grid */}
          <div className="grid grid-cols-1 xl:grid-cols-2 gap-8 mb-8">
            {/* Threat Trend Analysis */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="terminal-border rounded-lg p-6 bg-dark-100"
            >
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                <TrendingUp className="w-5 h-5 text-cyber-green mr-2" />
                Threat Trend Analysis
              </h3>
              <ResponsiveContainer width="100%" height={300}>
                <AreaChart data={threatTrendData}>
                  <defs>
                    <linearGradient id="colorCritical" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#ff0040" stopOpacity={0.8}/>
                      <stop offset="95%" stopColor="#ff0040" stopOpacity={0.1}/>
                    </linearGradient>
                    <linearGradient id="colorHigh" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#ff7b00" stopOpacity={0.8}/>
                      <stop offset="95%" stopColor="#ff7b00" stopOpacity={0.1}/>
                    </linearGradient>
                    <linearGradient id="colorMedium" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#fbbf24" stopOpacity={0.8}/>
                      <stop offset="95%" stopColor="#fbbf24" stopOpacity={0.1}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#3f3f46" />
                  <XAxis 
                    dataKey="date" 
                    stroke="#a1a1aa" 
                    tickFormatter={(value) => new Date(value).toLocaleDateString()}
                  />
                  <YAxis stroke="#a1a1aa" />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#27272a', border: '1px solid #3f3f46', borderRadius: '8px' }}
                    labelStyle={{ color: '#a1a1aa' }}
                  />
                  <Area type="monotone" dataKey="critical" stackId="1" stroke="#ff0040" fill="url(#colorCritical)" />
                  <Area type="monotone" dataKey="high" stackId="1" stroke="#ff7b00" fill="url(#colorHigh)" />
                  <Area type="monotone" dataKey="medium" stackId="1" stroke="#fbbf24" fill="url(#colorMedium)" />
                  <Area type="monotone" dataKey="low" stackId="1" stroke="#22d3ee" fill="#22d3ee" />
                </AreaChart>
              </ResponsiveContainer>
            </motion.div>

            {/* Detection Engine Performance */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="terminal-border rounded-lg p-6 bg-dark-100"
            >
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                <Shield className="w-5 h-5 text-cyber-blue mr-2" />
                Detection Engine Performance
              </h3>
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={detectionEnginePerformance} margin={{ top: 20, right: 30, left: 20, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#3f3f46" />
                  <XAxis 
                    dataKey="name" 
                    stroke="#a1a1aa" 
                    angle={-45}
                    textAnchor="end"
                    height={80}
                  />
                  <YAxis stroke="#a1a1aa" />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#27272a', border: '1px solid #3f3f46', borderRadius: '8px' }}
                  />
                  <Bar dataKey="detected" fill="#00ff88" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </motion.div>

            {/* Attack Vector Distribution */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="terminal-border rounded-lg p-6 bg-dark-100"
            >
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                <Target className="w-5 h-5 text-cyber-orange mr-2" />
                Attack Vector Distribution
              </h3>
              <div className="flex items-center">
                <ResponsiveContainer width="60%" height={250}>
                  <PieChart>
                    <Pie
                      data={attackVectorDistribution}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {attackVectorDistribution.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
                <div className="flex-1 space-y-3">
                  {attackVectorDistribution.map((item, index) => (
                    <div key={index} className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        <div 
                          className="w-3 h-3 rounded-full" 
                          style={{ backgroundColor: item.color }}
                        ></div>
                        <span className="text-dark-300 text-sm">{item.name}</span>
                      </div>
                      <span className="text-white font-mono text-sm">{item.value}%</span>
                    </div>
                  ))}
                </div>
              </div>
            </motion.div>

            {/* System Resource Utilization */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="terminal-border rounded-lg p-6 bg-dark-100"
            >
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                <Database className="w-5 h-5 text-cyber-green mr-2" />
                System Resource Utilization
              </h3>
              <ResponsiveContainer width="100%" height={250}>
                <LineChart data={systemMetrics}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#3f3f46" />
                  <XAxis dataKey="time" stroke="#a1a1aa" />
                  <YAxis stroke="#a1a1aa" domain={[0, 100]} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#27272a', border: '1px solid #3f3f46', borderRadius: '8px' }}
                  />
                  <Line type="monotone" dataKey="cpu" stroke="#ff7b00" strokeWidth={2} dot={{ r: 4 }} />
                  <Line type="monotone" dataKey="memory" stroke="#00ff88" strokeWidth={2} dot={{ r: 4 }} />
                  <Line type="monotone" dataKey="disk" stroke="#00d9ff" strokeWidth={2} dot={{ r: 4 }} />
                  <Line type="monotone" dataKey="network" stroke="#a855f7" strokeWidth={2} dot={{ r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
                {[
                  { name: 'CPU', value: 68, color: '#ff7b00' },
                  { name: 'Memory', value: 75, color: '#00ff88' },
                  { name: 'Disk', value: 48, color: '#00d9ff' },
                  { name: 'Network', value: 58, color: '#a855f7' }
                ].map((metric, index) => (
                  <div key={index} className="text-center">
                    <div className="text-xs text-dark-400">{metric.name}</div>
                    <div className="text-sm font-mono" style={{ color: metric.color }}>
                      {metric.value}%
                    </div>
                  </div>
                ))}
              </div>
            </motion.div>
          </div>

          {/* Advanced Analytics */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
            {/* Threat Landscape Radar */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 }}
              className="terminal-border rounded-lg p-6 bg-dark-100"
            >
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center">
                <Zap className="w-5 h-5 text-cyber-purple mr-2" />
                Threat Landscape
              </h3>
              <ResponsiveContainer width="100%" height={300}>
                <RadarChart data={threatRadarData}>
                  <PolarGrid stroke="#3f3f46" />
                  <PolarAngleAxis dataKey="subject" tick={{ fill: '#a1a1aa', fontSize: 12 }} />
                  <PolarRadiusAxis domain={[0, 150]} tick={{ fill: '#a1a1aa', fontSize: 10 }} />
                  <Radar name="Current Period" dataKey="A" stroke="#00ff88" fill="#00ff88" fillOpacity={0.2} />
                  <Radar name="Previous Period" dataKey="B" stroke="#ff7b00" fill="#ff7b00" fillOpacity={0.2} />
                  <Tooltip />
                </RadarChart>
              </ResponsiveContainer>
            </motion.div>

            {/* Incident Response Metrics */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5 }}
              className="terminal-border rounded-lg p-6 bg-dark-100 xl:col-span-2"
            >
              <h3 className="text-lg font-semibold text-white mb-6 flex items-center">
                <Clock className="w-5 h-5 text-cyber-blue mr-2" />
                Incident Response Performance
              </h3>
              <div className="space-y-6">
                {incidentResponseMetrics.map((metric, index) => (
                  <div key={index} className="space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="text-white font-medium">{metric.category}</span>
                      <div className="flex items-center space-x-4">
                        <span className="text-dark-400 text-sm">Target: {metric.target}{metric.unit}</span>
                        <span className={`font-mono ${metric.current <= metric.target ? 'text-green-400' : 'text-red-400'}`}>
                          {metric.current}{metric.unit}
                        </span>
                      </div>
                    </div>
                    <div className="w-full bg-dark-200 rounded-full h-2">
                      <div 
                        className={`h-2 rounded-full transition-all duration-500 ${
                          metric.current <= metric.target ? 'bg-green-400' : 'bg-red-400'
                        }`}
                        style={{ width: `${Math.min((metric.current / (metric.target * 2)) * 100, 100)}%` }}
                      ></div>
                    </div>
                    <div className="text-xs text-dark-400">
                      {metric.current <= metric.target ? '✓ Within target' : '⚠ Exceeds target'}
                    </div>
                  </div>
                ))}
              </div>
            </motion.div>
          </div>
        </div>
      </div>
    </div>
  )
}