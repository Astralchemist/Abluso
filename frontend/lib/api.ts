import { toast } from 'react-hot-toast'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const WS_BASE_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'

// API Response Types
export interface ApiResponse<T = any> {
  success: boolean
  data?: T
  message?: string
  error?: {
    code: string
    message: string
    details?: any
  }
  timestamp: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  has_next: boolean
  has_previous: boolean
}

// Authentication Types
export interface LoginRequest {
  username: string
  password: string
}

export interface User {
  id: string
  email: string
  full_name?: string
  role: 'admin' | 'analyst' | 'viewer'
  status: 'active' | 'inactive' | 'suspended'
  permissions?: string[]
  created_at: string
  last_login?: string
}

export interface TokenResponse {
  access_token: string
  token_type: string
  expires_in: number
  user: User
}

// Threat Detection Types
export interface ThreatDetection {
  id: string
  type: string
  severity: 'low' | 'medium' | 'high' | 'critical'
  confidence: number
  status: 'active' | 'investigating' | 'resolved' | 'false_positive'
  description: string
  source_ip?: string
  target_system?: string
  attack_vector?: string
  detection_engine: string
  detected_at: string
  resolved_at?: string
  metadata: Record<string, any>
}

// System Monitoring Types
export interface SystemHealth {
  overall_status: 'healthy' | 'warning' | 'critical' | 'unknown'
  monitored_systems: number
  active_alerts: number
  performance_score: number
  last_updated: string
  details: Record<string, any>
}

export interface DetectionEngine {
  name: string
  enabled: boolean
  status: 'online' | 'offline' | 'maintenance' | 'error'
  last_run?: string
  success_rate?: number
  avg_runtime?: number
  error_count: number
  config: Record<string, any>
}

// File Management Types
export interface FileMetadata {
  id: string
  original_filename: string
  file_size: number
  file_hash: string
  mime_type?: string
  file_type: 'threat_sample' | 'config' | 'report' | 'backup'
  status: 'uploaded' | 'scanning' | 'clean' | 'infected' | 'quarantined'
  uploaded_by: string
  uploaded_at: string
  scan_result?: Record<string, any>
  tags?: string[]
}

// Notification Types
export interface Notification {
  id: string
  title: string
  message: string
  type: 'info' | 'warning' | 'error' | 'success'
  priority: 'low' | 'medium' | 'high' | 'critical'
  is_read: boolean
  created_at: string
  action_url?: string
  metadata?: Record<string, any>
}

class ApiClient {
  private baseUrl: string
  private token: string | null = null

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl
    this.token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    const url = `${this.baseUrl}${endpoint}`
    
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
      ...options.headers,
    }

    if (this.token) {
      headers['Authorization'] = `Bearer ${this.token}`
    }

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      })

      const data = await response.json()

      if (!response.ok) {
        if (response.status === 401) {
          this.logout()
          toast.error('Session expired. Please log in again.')
        }
        throw new Error(data.error?.message || `HTTP ${response.status}`)
      }

      return data
    } catch (error) {
      console.error('API request failed:', error)
      throw error
    }
  }

  // Authentication Methods
  async login(credentials: LoginRequest): Promise<TokenResponse> {
    const response = await this.request<TokenResponse>('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify(credentials),
    })
    
    if (response.data) {
      this.token = response.data.access_token
      localStorage.setItem('access_token', this.token!)
      localStorage.setItem('user', JSON.stringify(response.data.user))
    }
    
    return response.data!
  }

  logout() {
    this.token = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
    window.location.href = '/login'
  }

  async getCurrentUser(): Promise<User> {
    const response = await this.request<User>('/api/v1/auth/me')
    return response.data!
  }

  // Dashboard Methods
  async getDashboardOverview(): Promise<{
    total_threats: number
    active_threats: number
    resolved_threats: number
    critical_alerts: number
    system_health: string
    detection_rate: number
    last_updated: string
  }> {
    const response = await this.request('/api/v1/dashboard/overview')
    return response.data!
  }

  async getRecentThreats(limit: number = 10): Promise<ThreatDetection[]> {
    const response = await this.request(`/api/v1/dashboard/recent-threats?limit=${limit}`)
    return response.data!
  }

  async getActiveDetections(): Promise<any[]> {
    const response = await this.request('/api/v1/dashboard/active-detections')
    return response.data!
  }

  async getSystemHealthSummary(): Promise<{
    overall_status: string
    monitored_systems: number
    active_alerts: number
    performance_score: number
  }> {
    const response = await this.request('/api/v1/dashboard/system-health')
    return response.data!
  }

  // Threat Detection Methods
  async getThreats(params?: {
    page?: number
    limit?: number
    severity?: string
    status?: string
    search?: string
  }): Promise<PaginatedResponse<ThreatDetection>> {
    const queryString = params ? '?' + new URLSearchParams(params as any).toString() : ''
    const response = await this.request<PaginatedResponse<ThreatDetection>>(
      `/api/v1/threats/threats${queryString}`
    )
    return response.data!
  }

  async getThreatById(id: string): Promise<ThreatDetection> {
    const response = await this.request<ThreatDetection>(`/api/v1/threats/threats/${id}`)
    return response.data!
  }

  async updateThreatStatus(id: string, status: string, notes?: string): Promise<void> {
    await this.request(`/api/v1/threats/threats/${id}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status, notes }),
    })
  }

  async runDetectionScan(target: string, engines?: string[]): Promise<{
    scan_id: string
    status: string
  }> {
    const response = await this.request('/api/v1/threats/scan/comprehensive', {
      method: 'POST',
      body: JSON.stringify({ target, engines }),
    })
    return response.data!
  }

  // File Management Methods
  async uploadFile(file: File, fileType: string, description?: string): Promise<FileMetadata> {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('file_type', fileType)
    if (description) formData.append('description', description)

    const response = await fetch(`${this.baseUrl}/api/v1/files/upload`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.token}`,
      },
      body: formData,
    })

    const data = await response.json()
    if (!response.ok) throw new Error(data.error?.message || 'Upload failed')
    
    return data.data
  }

  async getFiles(params?: {
    page?: number
    limit?: number
    file_type?: string
    status?: string
  }): Promise<PaginatedResponse<FileMetadata>> {
    const queryString = params ? '?' + new URLSearchParams(params as any).toString() : ''
    const response = await this.request<PaginatedResponse<FileMetadata>>(
      `/api/v1/files${queryString}`
    )
    return response.data!
  }

  async deleteFile(fileId: string): Promise<void> {
    await this.request(`/api/v1/files/${fileId}`, {
      method: 'DELETE',
    })
  }

  async quarantineFile(fileId: string, reason: string): Promise<void> {
    await this.request(`/api/v1/files/${fileId}/quarantine`, {
      method: 'POST',
      body: JSON.stringify({ reason }),
    })
  }

  // System Monitoring Methods
  async getSystemHealth(): Promise<SystemHealth> {
    const response = await this.request<SystemHealth>('/api/v1/monitoring/health')
    return response.data!
  }

  async getDetectionEngines(): Promise<DetectionEngine[]> {
    const response = await this.request<DetectionEngine[]>('/api/v1/monitoring/detection-engines')
    return response.data!
  }

  async toggleDetectionEngine(engineName: string, enabled: boolean): Promise<void> {
    await this.request(`/api/v1/monitoring/detection-engines/${engineName}`, {
      method: 'PUT',
      body: JSON.stringify({ enabled }),
    })
  }

  // Notification Methods
  async getNotifications(params?: {
    page?: number
    limit?: number
    is_read?: boolean
    priority?: string
  }): Promise<PaginatedResponse<Notification>> {
    const queryString = params ? '?' + new URLSearchParams(params as any).toString() : ''
    const response = await this.request<PaginatedResponse<Notification>>(
      `/api/v1/notifications${queryString}`
    )
    return response.data!
  }

  async markNotificationRead(notificationId: string): Promise<void> {
    await this.request(`/api/v1/notifications/${notificationId}/read`, {
      method: 'PUT',
    })
  }

  async markAllNotificationsRead(): Promise<void> {
    await this.request('/api/v1/notifications/mark-all-read', {
      method: 'PUT',
    })
  }

  // Admin Methods
  async getUsers(params?: {
    page?: number
    limit?: number
    role?: string
    status?: string
  }): Promise<PaginatedResponse<User>> {
    const queryString = params ? '?' + new URLSearchParams(params as any).toString() : ''
    const response = await this.request<PaginatedResponse<User>>(
      `/api/v1/admin/users${queryString}`
    )
    return response.data!
  }

  async createUser(userData: Partial<User> & { password: string }): Promise<User> {
    const response = await this.request<User>('/api/v1/admin/users', {
      method: 'POST',
      body: JSON.stringify(userData),
    })
    return response.data!
  }

  async updateUser(userId: string, userData: Partial<User>): Promise<User> {
    const response = await this.request<User>(`/api/v1/admin/users/${userId}`, {
      method: 'PUT',
      body: JSON.stringify(userData),
    })
    return response.data!
  }

  async deleteUser(userId: string): Promise<void> {
    await this.request(`/api/v1/admin/users/${userId}`, {
      method: 'DELETE',
    })
  }

  async getSystemStats(): Promise<{
    total_users: number
    active_users: number
    total_threats: number
    recent_threats: any[]
    system_health: SystemHealth
  }> {
    const response = await this.request('/api/v1/admin/stats')
    return response.data!
  }
}

// WebSocket Client
export class WebSocketClient {
  private ws: WebSocket | null = null
  private reconnectInterval: number = 5000
  private maxReconnectAttempts: number = 10
  private reconnectAttempts: number = 0
  private listeners: Map<string, Set<Function>> = new Map()

  constructor(private token: string) {}

  connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        const wsUrl = `${WS_BASE_URL}/ws?token=${this.token}`
        this.ws = new WebSocket(wsUrl)

        this.ws.onopen = () => {
          console.log('WebSocket connected')
          this.reconnectAttempts = 0
          resolve()
        }

        this.ws.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data)
            this.handleMessage(message)
          } catch (error) {
            console.error('Failed to parse WebSocket message:', error)
          }
        }

        this.ws.onclose = () => {
          console.log('WebSocket disconnected')
          this.attemptReconnect()
        }

        this.ws.onerror = (error) => {
          console.error('WebSocket error:', error)
          reject(error)
        }
      } catch (error) {
        reject(error)
      }
    })
  }

  private handleMessage(message: { type: string; data: any; timestamp: string }) {
    const listeners = this.listeners.get(message.type)
    if (listeners) {
      listeners.forEach(callback => callback(message.data))
    }
  }

  private attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++
      console.log(`Attempting to reconnect WebSocket (${this.reconnectAttempts}/${this.maxReconnectAttempts})`)
      
      setTimeout(() => {
        this.connect().catch(console.error)
      }, this.reconnectInterval)
    }
  }

  subscribe(messageType: string, callback: Function) {
    if (!this.listeners.has(messageType)) {
      this.listeners.set(messageType, new Set())
    }
    this.listeners.get(messageType)!.add(callback)
  }

  unsubscribe(messageType: string, callback: Function) {
    const listeners = this.listeners.get(messageType)
    if (listeners) {
      listeners.delete(callback)
    }
  }

  disconnect() {
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
    this.listeners.clear()
  }
}

// Export singleton instance
export const apiClient = new ApiClient()

// Helper function to create WebSocket client
export const createWebSocketClient = (token: string) => new WebSocketClient(token)