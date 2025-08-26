'use client'

import React, { createContext, useContext, useEffect, useRef, useState } from 'react'
import { WebSocketClient, createWebSocketClient } from './api'
import { useAuth } from './auth'
import toast from 'react-hot-toast'

interface WebSocketContextType {
  isConnected: boolean
  connectionStatus: 'connecting' | 'connected' | 'disconnected' | 'error'
  subscribe: (eventType: string, callback: (data: any) => void) => void
  unsubscribe: (eventType: string, callback: (data: any) => void) => void
}

const WebSocketContext = createContext<WebSocketContextType | null>(null)

export function WebSocketProvider({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuth()
  const [isConnected, setIsConnected] = useState(false)
  const [connectionStatus, setConnectionStatus] = useState<'connecting' | 'connected' | 'disconnected' | 'error'>('disconnected')
  const wsClient = useRef<WebSocketClient | null>(null)
  const subscribers = useRef<Map<string, Set<Function>>>(new Map())

  useEffect(() => {
    if (isAuthenticated) {
      connectWebSocket()
    } else {
      disconnectWebSocket()
    }

    return () => {
      disconnectWebSocket()
    }
  }, [isAuthenticated])

  const connectWebSocket = async () => {
    if (wsClient.current) return

    try {
      setConnectionStatus('connecting')
      const token = localStorage.getItem('access_token')
      if (!token) return

      wsClient.current = createWebSocketClient(token)
      
      await wsClient.current.connect()
      
      setIsConnected(true)
      setConnectionStatus('connected')
      
      // Set up default subscriptions
      wsClient.current.subscribe('new_threat', handleNewThreat)
      wsClient.current.subscribe('system_alert', handleSystemAlert)
      wsClient.current.subscribe('notification', handleNotification)
      wsClient.current.subscribe('engine_status', handleEngineStatus)
      
      console.log('WebSocket connected successfully')
    } catch (error) {
      console.error('WebSocket connection failed:', error)
      setIsConnected(false)
      setConnectionStatus('error')
      toast.error('Real-time updates unavailable')
    }
  }

  const disconnectWebSocket = () => {
    if (wsClient.current) {
      wsClient.current.disconnect()
      wsClient.current = null
    }
    setIsConnected(false)
    setConnectionStatus('disconnected')
    subscribers.current.clear()
  }

  const subscribe = (eventType: string, callback: (data: any) => void) => {
    if (!subscribers.current.has(eventType)) {
      subscribers.current.set(eventType, new Set())
    }
    subscribers.current.get(eventType)!.add(callback)

    // Also subscribe to WebSocket if connected
    if (wsClient.current) {
      wsClient.current.subscribe(eventType, callback)
    }
  }

  const unsubscribe = (eventType: string, callback: (data: any) => void) => {
    const eventSubscribers = subscribers.current.get(eventType)
    if (eventSubscribers) {
      eventSubscribers.delete(callback)
      if (eventSubscribers.size === 0) {
        subscribers.current.delete(eventType)
      }
    }

    if (wsClient.current) {
      wsClient.current.unsubscribe(eventType, callback)
    }
  }

  // Default event handlers
  const handleNewThreat = (data: any) => {
    toast.error(`New ${data.severity} threat detected: ${data.title}`, {
      duration: 6000,
      icon: '🚨'
    })
    
    // Trigger callbacks for any subscribers
    const callbacks = subscribers.current.get('new_threat')
    if (callbacks) {
      callbacks.forEach(callback => callback(data))
    }
  }

  const handleSystemAlert = (data: any) => {
    toast.error(`System Alert: ${data.message}`, {
      duration: 8000,
      icon: '⚠️'
    })

    const callbacks = subscribers.current.get('system_alert')
    if (callbacks) {
      callbacks.forEach(callback => callback(data))
    }
  }

  const handleNotification = (data: any) => {
    const toastIcon = data.type === 'error' ? '❌' : 
                     data.type === 'warning' ? '⚠️' : 
                     data.type === 'success' ? '✅' : 'ℹ️'
    
    toast(data.message, {
      duration: 4000,
      icon: toastIcon
    })

    const callbacks = subscribers.current.get('notification')
    if (callbacks) {
      callbacks.forEach(callback => callback(data))
    }
  }

  const handleEngineStatus = (data: any) => {
    if (data.status === 'offline') {
      toast.error(`Detection engine ${data.name} is offline`, {
        duration: 5000,
        icon: '🔴'
      })
    } else if (data.status === 'online' && data.was_offline) {
      toast.success(`Detection engine ${data.name} is back online`, {
        duration: 3000,
        icon: '🟢'
      })
    }

    const callbacks = subscribers.current.get('engine_status')
    if (callbacks) {
      callbacks.forEach(callback => callback(data))
    }
  }

  const value: WebSocketContextType = {
    isConnected,
    connectionStatus,
    subscribe,
    unsubscribe
  }

  return (
    <WebSocketContext.Provider value={value}>
      {children}
    </WebSocketContext.Provider>
  )
}

export function useWebSocket() {
  const context = useContext(WebSocketContext)
  if (!context) {
    throw new Error('useWebSocket must be used within a WebSocketProvider')
  }
  return context
}