'use client'

import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Shield, Bell, User, LogOut, Lock, Clock, MapPin } from 'lucide-react'
import { useAuth } from '@/lib/auth'
import { useWebSocket } from '@/lib/websocket-context'
import Sidebar from './Sidebar'
import FloatingActionPanel, { AIAssistantQuickPanel } from './FloatingActionPanel'
import NotificationPanel from './NotificationPanel'

interface SOCLayoutProps {
  children: React.ReactNode
  currentPath?: string
}

export default function SOCLayout({ children, currentPath }: SOCLayoutProps) {
  const [showNotifications, setShowNotifications] = useState(false)
  const [showUserMenu, setShowUserMenu] = useState(false)
  const [sessionTime, setSessionTime] = useState('7h 23m')
  const { user, logout, isAuthenticated } = useAuth()
  const { isConnected, connectionStatus } = useWebSocket()

  // Mock session timer - in production this would come from auth service
  useEffect(() => {
    const timer = setInterval(() => {
      // Update session timer logic here
    }, 60000)
    return () => clearInterval(timer)
  }, [])

  if (!isAuthenticated) {
    return <>{children}</>
  }

  return (
    <div className="min-h-screen bg-background text-white">
      {/* Side design cards */}
      <div className="side-card side-card-left grid-card">
        <div className="p-4">
          <h3 className="text-sm font-bold text-accent mb-2">SYSTEM STATUS</h3>
          <div className="space-y-1">
            <div className="flex justify-between text-xs">
              <span>CPU</span>
              <span className="text-accent">23%</span>
            </div>
            <div className="flex justify-between text-xs">
              <span>Memory</span>
              <span className="text-accent">1.2GB</span>
            </div>
            <div className="flex justify-between text-xs">
              <span>Network</span>
              <span className="text-green-400">45ms</span>
            </div>
          </div>
        </div>
      </div>

      <div className="side-card side-card-right rgb-frame">
        <div className="bg-card rounded-md p-4 h-full">
          <h3 className="text-sm font-bold text-accent mb-2">THREAT LEVEL</h3>
          <div className="space-y-2">
            <div className="w-full bg-gray-700 rounded-full h-2">
              <div className="bg-red-500 h-2 rounded-full" style={{ width: '75%' }}></div>
            </div>
            <p className="text-xs text-muted">HIGH ALERT</p>
          </div>
        </div>
      </div>

      {/* Sidebar Navigation */}
      <Sidebar currentPath={currentPath} />

      {/* Main Content Area */}
      <div className="ml-64 min-h-screen">
        {/* Header */}
        <header className="bg-card border-b border-gray-600">
          <div className="h-16 px-6 flex items-center justify-between">
            {/* Threat Status Indicator */}
            <div className="flex items-center space-x-6">
              <motion.div 
                className="flex items-center space-x-2"
                animate={{ 
                  scale: [1, 1.02, 1],
                }}
                transition={{ 
                  duration: 2, 
                  repeat: Infinity,
                  ease: "easeInOut"
                }}
              >
                <Shield className="w-6 h-6 text-alert-critical" />
                <span className="font-bold text-primary-frost">THREAT MONITOR</span>
              </motion.div>
              
              <div className="text-sm text-primary-steel">
                <span className="text-alert-critical font-bold">3 Critical</span>
                <span className="mx-2">•</span>
                <span className="text-alert-high font-bold">7 High</span>
                <span className="mx-2">•</span>
                <span className="text-alert-medium font-bold">12 Medium</span>
              </div>
            </div>

            {/* Right Section */}
            <div className="flex items-center space-x-4">
              {/* Connection Status */}
              <div className="flex items-center space-x-2">
                <div className={`w-3 h-3 rounded-full ${
                  connectionStatus === 'connected' ? 'bg-accent-quantum' :
                  connectionStatus === 'connecting' ? 'bg-accent-plasma animate-pulse' :
                  connectionStatus === 'error' ? 'bg-alert-critical' : 'bg-alert-low'
                }`}></div>
                <span className="text-sm font-mono text-primary-steel">
                  {connectionStatus === 'connected' ? 'LIVE' :
                   connectionStatus === 'connecting' ? 'CONNECTING' :
                   connectionStatus === 'error' ? 'ERROR' : 'OFFLINE'}
                </span>
              </div>

              {/* Notifications */}
              <button
                onClick={() => setShowNotifications(true)}
                className="relative p-2 text-primary-steel hover:text-accent-quantum transition-colors hover-glow"
              >
                <Bell className="w-5 h-5" />
                <span className="absolute -top-1 -right-1 w-5 h-5 bg-alert-critical text-white text-xs font-bold rounded-full flex items-center justify-center pulse-animation">
                  3
                </span>
              </button>

              {/* Session Status */}
              <div className="flex items-center space-x-4 px-3 py-1 bg-midnight-graphite rounded-lg">
                <div className="flex items-center space-x-1 text-xs text-primary-steel">
                  <Clock className="w-3 h-3" />
                  <span>{sessionTime}</span>
                </div>
                <div className="flex items-center space-x-1 text-xs text-accent-quantum">
                  <Lock className="w-3 h-3" />
                  <span>MFA</span>
                </div>
                <div className="flex items-center space-x-1 text-xs text-primary-steel">
                  <MapPin className="w-3 h-3" />
                  <span>SOC-01</span>
                </div>
              </div>

              {/* User Menu */}
              {user && (
                <div className="relative">
                  <button
                    onClick={() => setShowUserMenu(!showUserMenu)}
                    className="flex items-center space-x-2 p-2 rounded-lg hover:bg-midnight-graphite transition-colors focus-ring"
                  >
                    <User className="w-5 h-5 text-accent-quantum" />
                    <span className="text-primary-frost text-sm font-medium">
                      {user.full_name || 'Analyst'}
                    </span>
                  </button>
                  
                  {showUserMenu && (
                    <motion.div 
                      initial={{ opacity: 0, y: -10, scale: 0.95 }}
                      animate={{ opacity: 1, y: 0, scale: 1 }}
                      className="absolute right-0 mt-2 w-64 soc-card"
                      onMouseLeave={() => setShowUserMenu(false)}
                    >
                      <div className="p-4 border-b border-primary-frost/10">
                        <div className="flex items-center space-x-3">
                          <div className="w-12 h-12 bg-accent-neural rounded-full flex items-center justify-center">
                            <span className="text-lg font-bold text-white">
                              {user.full_name ? user.full_name.charAt(0) : user.email.charAt(0)}
                            </span>
                          </div>
                          <div>
                            <p className="font-bold text-primary-frost">{user.full_name || 'Security Analyst'}</p>
                            <p className="text-sm text-primary-steel">{user.email}</p>
                            <p className="text-xs font-bold text-accent-quantum uppercase">{user.role} • Level 3</p>
                          </div>
                        </div>
                      </div>
                      
                      <div className="p-2 space-y-1">
                        <button className="w-full flex items-center space-x-2 p-2 text-left text-primary-steel hover:text-primary-frost hover:bg-midnight-graphite rounded transition-colors">
                          <User className="w-4 h-4" />
                          <span>Profile Settings</span>
                        </button>
                        <button className="w-full flex items-center space-x-2 p-2 text-left text-primary-steel hover:text-primary-frost hover:bg-midnight-graphite rounded transition-colors">
                          <Bell className="w-4 h-4" />
                          <span>Notification Preferences</span>
                        </button>
                        <button className="w-full flex items-center space-x-2 p-2 text-left text-primary-steel hover:text-primary-frost hover:bg-midnight-graphite rounded transition-colors">
                          <Shield className="w-4 h-4" />
                          <span>Activity Log</span>
                        </button>
                        <div className="border-t border-primary-frost/10 pt-2 mt-2">
                          <button className="w-full flex items-center space-x-2 p-2 text-left text-primary-steel hover:text-primary-frost hover:bg-midnight-graphite rounded transition-colors">
                            <Lock className="w-4 h-4" />
                            <span>Lock Session</span>
                          </button>
                          <button
                            onClick={logout}
                            className="w-full flex items-center space-x-2 p-2 text-left text-alert-critical hover:text-alert-critical hover:bg-alert-critical/10 rounded transition-colors"
                          >
                            <LogOut className="w-4 h-4" />
                            <span>Secure Logout</span>
                          </button>
                        </div>
                      </div>
                    </motion.div>
                  )}
                </div>
              )}
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="p-6">
          {children}
        </main>
      </div>

      {/* Floating Components */}
      <FloatingActionPanel />
      <AIAssistantQuickPanel />

      {/* Notifications Panel */}
      <NotificationPanel 
        isOpen={showNotifications}
        onClose={() => setShowNotifications(false)}
      />

      {/* Status Bar */}
      <div className="fixed bottom-0 left-64 right-0 h-10 bg-midnight-graphite border-t border-primary-frost/10 flex items-center justify-between px-6 z-500">
        <div className="flex items-center space-x-6 text-xs font-mono text-primary-steel">
          <span>Detection Engines: 12/12 Online</span>
          <span>CPU: 23%</span>
          <span>Memory: 1.2GB</span>
          <span>Network: 45ms</span>
        </div>
        <div className="flex items-center space-x-4 text-xs font-mono text-primary-steel">
          <span>Last Update: {new Date().toLocaleTimeString()}</span>
          <div className="w-2 h-2 bg-accent-quantum rounded-full pulse-animation"></div>
        </div>
      </div>
    </div>
  )
}