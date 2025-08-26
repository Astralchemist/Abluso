'use client'

import React, { useState } from 'react'
import { 
  Terminal, 
  Shield, 
  Activity, 
  Database, 
  Settings, 
  Menu, 
  X,
  AlertTriangle,
  Bell,
  User,
  LogOut,
  BookOpen
} from 'lucide-react'
import { useAuth } from '@/lib/auth'
import NotificationPanel from './NotificationPanel'

function NotificationButton() {
  const [showNotifications, setShowNotifications] = useState(false)
  const [unreadCount, setUnreadCount] = useState(3) // Mock data

  return (
    <>
      <button
        onClick={() => setShowNotifications(true)}
        className="relative p-2 text-muted hover:text-accent transition-colors"
      >
        <Bell className="w-5 h-5" />
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 w-5 h-5 bg-accent text-white text-xs font-bold rounded-full flex items-center justify-center">
            {unreadCount > 9 ? '9+' : unreadCount}
          </span>
        )}
      </button>
      <NotificationPanel 
        isOpen={showNotifications} 
        onClose={() => setShowNotifications(false)} 
      />
    </>
  )
}

export default function Navbar() {
  const [isOpen, setIsOpen] = useState(false)
  const [showUserMenu, setShowUserMenu] = useState(false)
  const { user, logout, isAuthenticated } = useAuth()

  return (
    <nav className="bg-card border-b border-gray-600">
      <div className="max-w-7xl mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center space-x-3">
            <div className="relative">
              <div className="w-10 h-10 bg-accent rounded-lg flex items-center justify-center relative overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-br from-accent/20 to-transparent"></div>
                <Terminal className="w-6 h-6 text-white relative z-10" />
              </div>
            </div>
            <div className="flex flex-col">
              <span className="text-xl font-bold text-white leading-none">ABLUSO</span>
              <span className="text-xs text-accent font-medium leading-none">SOC PLATFORM</span>
            </div>
          </div>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-6">
            {navItems.map((item, index) => (
              <a
                key={index}
                href={item.href}
                className="flex items-center space-x-2 text-white hover:text-accent transition-colors px-3 py-2"
              >
                <item.icon className="w-4 h-4" />
                <span>{item.name}</span>
              </a>
            ))}
          </div>

          {/* Right side actions */}
          <div className="flex items-center space-x-4">
            {isAuthenticated && <NotificationButton />}
            
            {isAuthenticated && user && (
              <div className="relative">
                <button
                  onClick={() => setShowUserMenu(!showUserMenu)}
                  className="flex items-center space-x-2 px-3 py-2 rounded hover:bg-gray-700 transition-colors"
                >
                  <User className="w-5 h-5 text-accent" />
                  <span className="text-white text-sm">{user.full_name || user.email}</span>
                </button>
                
                {showUserMenu && (
                  <div className="absolute right-0 mt-2 w-48 bg-card border border-gray-600 rounded-lg shadow-lg">
                    <div className="p-3 border-b border-gray-600">
                      <p className="text-white font-medium">{user.full_name}</p>
                      <p className="text-muted text-sm">{user.email}</p>
                      <p className="text-accent text-xs uppercase">{user.role}</p>
                    </div>
                    <button
                      onClick={logout}
                      className="w-full flex items-center space-x-2 p-3 text-left text-muted hover:text-accent hover:bg-gray-700 transition-colors"
                    >
                      <LogOut className="w-4 h-4" />
                      <span>Logout</span>
                    </button>
                  </div>
                )}
              </div>
            )}

            {/* Mobile menu toggle */}
            <div className="md:hidden">
              <div className="menu-toggle" onClick={() => setIsOpen(!isOpen)}>
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
          </div>
        </div>

        {/* Mobile Navigation */}
        <div className={`mobile-menu ${isOpen ? 'active' : ''}`}>
          <div className="px-4 py-4 space-y-2">
            {navItems.map((item, index) => (
              <a
                key={index}
                href={item.href}
                className="flex items-center space-x-3 text-white hover:text-accent transition-colors py-2"
                onClick={() => setIsOpen(false)}
              >
                <item.icon className="w-5 h-5" />
                <span>{item.name}</span>
              </a>
            ))}
          </div>
        </div>
      </div>
    </nav>
  )
}

const navItems = [
  { name: 'Dashboard', href: '/dashboard', icon: Activity },
  { name: 'Threat Detection', href: '/threats', icon: Shield },
  { name: 'Incidents', href: '/incidents', icon: AlertTriangle },
  { name: 'Analytics', href: '/analytics', icon: Database },
  { name: 'Documentation', href: '/docs', icon: BookOpen },
  { name: 'Settings', href: '/settings', icon: Settings },
]