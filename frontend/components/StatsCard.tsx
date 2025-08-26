'use client'

import React from 'react'
import { motion } from 'framer-motion'
import { LucideIcon, TrendingUp, TrendingDown } from 'lucide-react'

interface StatsCardProps {
  icon: LucideIcon
  title: string
  value: string
  change: string
  changeType: 'positive' | 'negative'
}

export default function StatsCard({ icon: Icon, title, value, change, changeType }: StatsCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
      className="terminal-border rounded-lg p-6 bg-dark-100 hover:cyber-glow transition-all duration-300 group scan-line"
    >
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-3">
          <Icon className="w-8 h-8 text-cyber-green group-hover:animate-pulse" />
          <h3 className="text-lg font-semibold text-white">{title}</h3>
        </div>
      </div>
      
      <div className="space-y-2">
        <div className="text-3xl font-bold text-white font-mono">{value}</div>
        <div className="flex items-center space-x-1">
          {changeType === 'positive' ? (
            <TrendingUp className="w-4 h-4 text-cyber-green" />
          ) : (
            <TrendingDown className="w-4 h-4 text-cyber-red" />
          )}
          <span className={`text-sm font-medium ${
            changeType === 'positive' ? 'text-cyber-green' : 'text-cyber-red'
          }`}>
            {change}
          </span>
          <span className="text-dark-500 text-sm">vs last period</span>
        </div>
      </div>
      
      {/* Animated progress bar */}
      <div className="mt-4 h-1 bg-dark-200 rounded-full overflow-hidden">
        <motion.div
          className="h-full bg-gradient-to-r from-cyber-green to-cyber-blue"
          initial={{ width: '0%' }}
          whileInView={{ width: '75%' }}
          transition={{ duration: 1.5, delay: 0.5 }}
        />
      </div>
    </motion.div>
  )
}