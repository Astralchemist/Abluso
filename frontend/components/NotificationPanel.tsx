'use client'

import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Bell, 
  X, 
  AlertTriangle, 
  Info, 
  CheckCircle, 
  XCircle,
  Clock,
  ExternalLink,
  MarkAsRead,
  Trash2
} from 'lucide-react'
import { apiClient, Notification } from '@/lib/api'
import { useRealtimeNotifications } from '@/lib/websocket'

const notificationIcons = {
  info: Info,
  warning: AlertTriangle,
  error: XCircle,
  success: CheckCircle
}

const notificationColors = {
  info: 'text-blue-400 border-blue-400/20 bg-blue-400/5',
  warning: 'text-yellow-400 border-yellow-400/20 bg-yellow-400/5',
  error: 'text-red-400 border-red-400/20 bg-red-400/5',
  success: 'text-green-400 border-green-400/20 bg-green-400/5'
}

const priorityColors = {
  low: 'text-gray-400',
  medium: 'text-blue-400',
  high: 'text-orange-400',
  critical: 'text-red-400'
}

interface NotificationPanelProps {
  isOpen: boolean
  onClose: () => void
}

export default function NotificationPanel({ isOpen, onClose }: NotificationPanelProps) {
  const [notifications, setNotifications] = useState<Notification[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<'all' | 'unread' | 'critical'>('all')
  
  const realtimeNotifications = useRealtimeNotifications()

  // Load initial notifications
  useEffect(() => {
    if (isOpen) {
      loadNotifications()
    }
  }, [isOpen])

  // Handle real-time notifications
  useEffect(() => {
    if (realtimeNotifications.length > 0) {
      const latestNotification = realtimeNotifications[0]
      setNotifications(prev => {
        const exists = prev.find(n => n.id === latestNotification.id)
        if (exists) {
          return prev.map(n => n.id === latestNotification.id ? latestNotification : n)
        }
        return [latestNotification, ...prev]
      })
    }
  }, [realtimeNotifications])

  const loadNotifications = async () => {
    try {
      setLoading(true)
      const response = await apiClient.getNotifications({ limit: 50 })
      setNotifications(response.items)
    } catch (error) {
      console.error('Failed to load notifications:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleMarkAsRead = async (notificationId: string) => {
    try {
      await apiClient.markNotificationRead(notificationId)
      setNotifications(prev => prev.map(n => 
        n.id === notificationId ? { ...n, is_read: true } : n
      ))
    } catch (error) {
      console.error('Failed to mark notification as read:', error)
    }
  }

  const handleMarkAllAsRead = async () => {
    try {
      await apiClient.markAllNotificationsRead()
      setNotifications(prev => prev.map(n => ({ ...n, is_read: true })))
    } catch (error) {
      console.error('Failed to mark all notifications as read:', error)
    }
  }

  const getFilteredNotifications = () => {
    switch (filter) {
      case 'unread':
        return notifications.filter(n => !n.is_read)
      case 'critical':
        return notifications.filter(n => n.priority === 'critical')
      default:
        return notifications
    }
  }

  const filteredNotifications = getFilteredNotifications()
  const unreadCount = notifications.filter(n => !n.is_read).length

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/20 z-40"
            onClick={onClose}
          />
          
          {/* Panel */}
          <motion.div
            initial={{ opacity: 0, x: '100%' }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: '100%' }}
            transition={{ type: 'spring', damping: 20, stiffness: 300 }}
            className="fixed right-0 top-0 h-full w-full max-w-md bg-dark-100 border-l border-dark-300 z-50 flex flex-col"
          >
            {/* Header */}
            <div className="flex items-center justify-between p-4 border-b border-dark-300">
              <div className="flex items-center space-x-3">
                <Bell className="w-6 h-6 text-cyber-green" />
                <h2 className="text-lg font-semibold text-white">Notifications</h2>
                {unreadCount > 0 && (
                  <span className="px-2 py-1 bg-cyber-green text-dark-50 text-xs font-bold rounded-full">
                    {unreadCount}
                  </span>
                )}
              </div>
              <button
                onClick={onClose}
                className="p-2 text-dark-400 hover:text-white transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Filter Tabs */}
            <div className="flex border-b border-dark-300">
              {[
                { key: 'all', label: 'All', count: notifications.length },
                { key: 'unread', label: 'Unread', count: unreadCount },
                { key: 'critical', label: 'Critical', count: notifications.filter(n => n.priority === 'critical').length }
              ].map(({ key, label, count }) => (
                <button
                  key={key}
                  onClick={() => setFilter(key as any)}
                  className={`flex-1 px-4 py-3 text-sm font-medium transition-colors ${
                    filter === key
                      ? 'text-cyber-green border-b-2 border-cyber-green bg-cyber-green/5'
                      : 'text-dark-400 hover:text-white'
                  }`}
                >
                  {label} {count > 0 && `(${count})`}
                </button>
              ))}
            </div>

            {/* Actions */}
            {unreadCount > 0 && (
              <div className="p-4 border-b border-dark-300">
                <button
                  onClick={handleMarkAllAsRead}
                  className="w-full px-4 py-2 bg-dark-200 text-dark-300 rounded-lg hover:bg-dark-300 hover:text-white transition-colors text-sm"
                >
                  Mark All as Read
                </button>
              </div>
            )}

            {/* Notifications List */}
            <div className="flex-1 overflow-y-auto">
              {loading ? (
                <div className="flex items-center justify-center p-8">
                  <div className="flex items-center space-x-2">
                    <div className="w-4 h-4 border-2 border-cyber-green border-t-transparent rounded-full animate-spin"></div>
                    <span className="text-dark-400">Loading...</span>
                  </div>
                </div>
              ) : filteredNotifications.length === 0 ? (
                <div className="flex flex-col items-center justify-center p-8 text-center">
                  <Bell className="w-12 h-12 text-dark-400 mb-4" />
                  <p className="text-dark-400">
                    {filter === 'unread' ? 'No unread notifications' : 
                     filter === 'critical' ? 'No critical notifications' : 
                     'No notifications'}
                  </p>
                </div>
              ) : (
                <div className="p-4 space-y-3">
                  <AnimatePresence>
                    {filteredNotifications.map((notification, index) => {
                      const Icon = notificationIcons[notification.type]
                      return (
                        <motion.div
                          key={notification.id}
                          initial={{ opacity: 0, y: 20 }}
                          animate={{ opacity: 1, y: 0 }}
                          exit={{ opacity: 0, y: -20 }}
                          transition={{ delay: index * 0.05 }}
                          className={`p-4 rounded-lg border transition-all duration-300 ${notificationColors[notification.type]} ${
                            !notification.is_read ? 'border-l-4 border-l-cyber-green' : ''
                          }`}
                        >
                          <div className="flex items-start space-x-3">
                            <Icon className={`w-5 h-5 mt-0.5 ${notificationColors[notification.type].split(' ')[0]}`} />
                            <div className="flex-1 min-w-0">
                              <div className="flex items-center justify-between mb-1">
                                <h3 className={`font-medium text-sm ${!notification.is_read ? 'text-white' : 'text-dark-300'}`}>
                                  {notification.title}
                                </h3>
                                <div className="flex items-center space-x-1">
                                  <span className={`w-2 h-2 rounded-full ${priorityColors[notification.priority]}`}></span>
                                  <span className="text-xs text-dark-500">{notification.priority}</span>
                                </div>
                              </div>
                              <p className={`text-sm mb-2 ${!notification.is_read ? 'text-dark-300' : 'text-dark-400'}`}>
                                {notification.message}
                              </p>
                              <div className="flex items-center justify-between">
                                <div className="flex items-center space-x-2 text-xs text-dark-500">
                                  <Clock className="w-3 h-3" />
                                  <span>{new Date(notification.created_at).toLocaleString()}</span>
                                </div>
                                <div className="flex items-center space-x-2">
                                  {notification.action_url && (
                                    <button className="p-1 text-dark-400 hover:text-cyber-green transition-colors">
                                      <ExternalLink className="w-3 h-3" />
                                    </button>
                                  )}
                                  {!notification.is_read && (
                                    <button
                                      onClick={() => handleMarkAsRead(notification.id)}
                                      className="p-1 text-dark-400 hover:text-cyber-green transition-colors"
                                      title="Mark as read"
                                    >
                                      <CheckCircle className="w-3 h-3" />
                                    </button>
                                  )}
                                </div>
                              </div>
                            </div>
                          </div>
                        </motion.div>
                      )
                    })}
                  </AnimatePresence>
                </div>
              )}
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  )
}