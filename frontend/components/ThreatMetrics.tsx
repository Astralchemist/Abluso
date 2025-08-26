'use client'

import React from 'react'
import { motion } from 'framer-motion'
import { AreaChart, Area, XAxis, YAxis, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts'
import { AlertTriangle, Shield, Zap } from 'lucide-react'

const threatData = [
  { time: '00:00', threats: 12, blocked: 45, scanned: 1200 },
  { time: '04:00', threats: 19, blocked: 67, scanned: 1450 },
  { time: '08:00', threats: 35, blocked: 89, scanned: 1800 },
  { time: '12:00', threats: 28, blocked: 76, scanned: 2100 },
  { time: '16:00', threats: 42, blocked: 92, scanned: 1950 },
  { time: '20:00', threats: 31, blocked: 78, scanned: 1600 },
]

const attackTypes = [
  { name: 'Browser Exploits', value: 35, color: '#00ff88' },
  { name: 'Kernel Attacks', value: 28, color: '#ff7b00' },
  { name: 'Persistence', value: 22, color: '#00d9ff' },
  { name: 'Living off Land', value: 15, color: '#a855f7' },
]

const detectionEngines = [
  { name: 'JIT Detection', active: 12, threats: 45 },
  { name: 'Kernel Monitor', active: 8, threats: 32 },
  { name: 'Persistence Hunter', active: 15, threats: 28 },
  { name: 'GPU Security', active: 6, threats: 18 },
  { name: 'LOTL Detection', active: 9, threats: 23 },
]

export default function ThreatMetrics() {
  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
      {/* Threat Timeline */}
      <motion.div
        initial={{ opacity: 0, x: -20 }}
        whileInView={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="terminal-border rounded-lg p-6 bg-dark-100"
      >
        <div className="flex items-center mb-6">
          <AlertTriangle className="w-6 h-6 text-cyber-orange mr-3" />
          <h3 className="text-xl font-semibold text-white">24h Threat Activity</h3>
        </div>
        <ResponsiveContainer width="100%" height={300}>
          <AreaChart data={threatData}>
            <defs>
              <linearGradient id="colorThreats" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#ff7b00" stopOpacity={0.8}/>
                <stop offset="95%" stopColor="#ff7b00" stopOpacity={0}/>
              </linearGradient>
              <linearGradient id="colorBlocked" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#00ff88" stopOpacity={0.8}/>
                <stop offset="95%" stopColor="#00ff88" stopOpacity={0}/>
              </linearGradient>
            </defs>
            <XAxis 
              dataKey="time" 
              axisLine={false} 
              tickLine={false}
              tick={{ fill: '#a1a1aa', fontSize: 12 }}
            />
            <YAxis 
              axisLine={false} 
              tickLine={false}
              tick={{ fill: '#a1a1aa', fontSize: 12 }}
            />
            <Area
              type="monotone"
              dataKey="threats"
              stroke="#ff7b00"
              fillOpacity={1}
              fill="url(#colorThreats)"
            />
            <Area
              type="monotone"
              dataKey="blocked"
              stroke="#00ff88"
              fillOpacity={1}
              fill="url(#colorBlocked)"
            />
          </AreaChart>
        </ResponsiveContainer>
        <div className="flex justify-center space-x-6 mt-4">
          <div className="flex items-center">
            <div className="w-3 h-3 bg-cyber-orange rounded-full mr-2"></div>
            <span className="text-sm text-dark-400">Threats Detected</span>
          </div>
          <div className="flex items-center">
            <div className="w-3 h-3 bg-cyber-green rounded-full mr-2"></div>
            <span className="text-sm text-dark-400">Threats Blocked</span>
          </div>
        </div>
      </motion.div>

      {/* Attack Distribution */}
      <motion.div
        initial={{ opacity: 0, x: 20 }}
        whileInView={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="terminal-border rounded-lg p-6 bg-dark-100"
      >
        <div className="flex items-center mb-6">
          <Zap className="w-6 h-6 text-cyber-blue mr-3" />
          <h3 className="text-xl font-semibold text-white">Attack Vector Distribution</h3>
        </div>
        <div className="flex items-center justify-center">
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={attackTypes}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={100}
                paddingAngle={5}
                dataKey="value"
              >
                {attackTypes.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="grid grid-cols-2 gap-4 mt-4">
          {attackTypes.map((type, index) => (
            <div key={index} className="flex items-center">
              <div 
                className="w-3 h-3 rounded-full mr-2"
                style={{ backgroundColor: type.color }}
              ></div>
              <span className="text-sm text-dark-400">{type.name}</span>
              <span className="text-sm text-white ml-auto font-mono">{type.value}%</span>
            </div>
          ))}
        </div>
      </motion.div>

      {/* Detection Engines Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="terminal-border rounded-lg p-6 bg-dark-100 lg:col-span-2"
      >
        <div className="flex items-center mb-6">
          <Shield className="w-6 h-6 text-cyber-green mr-3" />
          <h3 className="text-xl font-semibold text-white">Detection Engine Performance</h3>
        </div>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={detectionEngines} margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
            <XAxis 
              dataKey="name" 
              axisLine={false} 
              tickLine={false}
              tick={{ fill: '#a1a1aa', fontSize: 12 }}
              angle={-45}
              textAnchor="end"
              height={100}
            />
            <YAxis 
              axisLine={false} 
              tickLine={false}
              tick={{ fill: '#a1a1aa', fontSize: 12 }}
            />
            <Bar 
              dataKey="active" 
              fill="#00ff88" 
              radius={[4, 4, 0, 0]}
              name="Active Monitors"
            />
            <Bar 
              dataKey="threats" 
              fill="#ff7b00" 
              radius={[4, 4, 0, 0]}
              name="Threats Detected"
            />
          </BarChart>
        </ResponsiveContainer>
        <div className="flex justify-center space-x-6 mt-4">
          <div className="flex items-center">
            <div className="w-3 h-3 bg-cyber-green rounded-full mr-2"></div>
            <span className="text-sm text-dark-400">Active Monitors</span>
          </div>
          <div className="flex items-center">
            <div className="w-3 h-3 bg-cyber-orange rounded-full mr-2"></div>
            <span className="text-sm text-dark-400">Threats Detected</span>
          </div>
        </div>
      </motion.div>
    </div>
  )
}