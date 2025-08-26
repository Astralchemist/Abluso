'use client'

import { createContext, useContext, useEffect, useState, ReactNode } from 'react'
import { createWebSocketClient, WebSocketClient } from './api'

interface WebSocketContextType {
  isConnected: boolean
  subscribe: (messageType: string, callback: Function) => void
  unsubscribe: (messageType: string, callback: Function) => void
  lastMessage: any
  connectionError: string | null
}

const WebSocketContext = createContext<WebSocketContextType>({
  isConnected: false,
  subscribe: () => {},
  unsubscribe: () => {},
  lastMessage: null,
  connectionError: null,
})

export const useWebSocket = () => useContext(WebSocketContext)

interface WebSocketProviderProps {
  children: ReactNode
  token: string | null
}

export function WebSocketProvider({ children, token }: WebSocketProviderProps) {
  const [client, setClient] = useState<WebSocketClient | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState<any>(null)
  const [connectionError, setConnectionError] = useState<string | null>(null)

  useEffect(() => {
    if (!token) {
      setIsConnected(false)
      setClient(null)
      return
    }

    const wsClient = createWebSocketClient(token)
    
    wsClient.connect()
      .then(() => {
        setIsConnected(true)
        setConnectionError(null)
        setClient(wsClient)
        
        // Subscribe to all message types for debugging
        wsClient.subscribe('*', (data: any) => {
          setLastMessage({ type: '*', data, timestamp: new Date() })
        })
      })
      .catch((error) => {
        console.error('WebSocket connection failed:', error)
        setConnectionError(error.message)
        setIsConnected(false)
      })

    return () => {
      if (wsClient) {
        wsClient.disconnect()
      }
    }
  }, [token])

  const subscribe = (messageType: string, callback: Function) => {
    if (client) {
      client.subscribe(messageType, callback)
    }
  }

  const unsubscribe = (messageType: string, callback: Function) => {
    if (client) {
      client.unsubscribe(messageType, callback)
    }
  }

  return (
    <WebSocketContext.Provider
      value={{
        isConnected,
        subscribe,
        unsubscribe,
        lastMessage,
        connectionError,
      }}
    >
      {children}
    </WebSocketContext.Provider>
  )
}

// Custom hooks for specific message types
export function useRealtimeThreats() {
  const { subscribe, unsubscribe } = useWebSocket()
  const [threats, setThreats] = useState<any[]>([])

  useEffect(() => {
    const handleThreatAlert = (data: any) => {
      setThreats(prev => [data, ...prev.slice(0, 49)]) // Keep last 50 threats
    }

    subscribe('threat_alert', handleThreatAlert)
    subscribe('threat_detected', handleThreatAlert)
    
    return () => {
      unsubscribe('threat_alert', handleThreatAlert)
      unsubscribe('threat_detected', handleThreatAlert)
    }
  }, [subscribe, unsubscribe])

  return threats
}

export function useRealtimeSystemStatus() {
  const { subscribe, unsubscribe } = useWebSocket()
  const [systemStatus, setSystemStatus] = useState<any>(null)

  useEffect(() => {
    const handleSystemUpdate = (data: any) => {
      setSystemStatus(data)
    }

    subscribe('system_status', handleSystemUpdate)
    subscribe('system_alert', handleSystemUpdate)
    
    return () => {
      unsubscribe('system_status', handleSystemUpdate)
      unsubscribe('system_alert', handleSystemUpdate)
    }
  }, [subscribe, unsubscribe])

  return systemStatus
}

export function useRealtimeNotifications() {
  const { subscribe, unsubscribe } = useWebSocket()
  const [notifications, setNotifications] = useState<any[]>([])

  useEffect(() => {
    const handleNotification = (data: any) => {
      setNotifications(prev => [data, ...prev.slice(0, 19)]) // Keep last 20 notifications
    }

    subscribe('notification', handleNotification)
    subscribe('alert', handleNotification)
    
    return () => {
      unsubscribe('notification', handleNotification)
      unsubscribe('alert', handleNotification)
    }
  }, [subscribe, unsubscribe])

  return notifications
}