'use client'

import React, { useState, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  Users, 
  Shield, 
  Settings, 
  Activity, 
  AlertTriangle,
  Plus,
  Edit,
  Trash2,
  Search,
  RefreshCw,
  Crown,
  Eye,
  UserCheck,
  UserX,
  Database,
  Server,
  Zap
} from 'lucide-react'
import Navbar from '@/components/Navbar'
import { apiClient, User } from '@/lib/api'

const roleColors = {
  admin: 'text-red-400 bg-red-400/10 border-red-400/20',
  analyst: 'text-blue-400 bg-blue-400/10 border-blue-400/20',
  viewer: 'text-green-400 bg-green-400/10 border-green-400/20'
}

const statusColors = {
  active: 'text-green-400 bg-green-400/10 border-green-400/20',
  inactive: 'text-yellow-400 bg-yellow-400/10 border-yellow-400/20',
  suspended: 'text-red-400 bg-red-400/10 border-red-400/20'
}

const roleIcons = {
  admin: Crown,
  analyst: Shield,
  viewer: Eye
}

export default function AdminPage() {
  const [users, setUsers] = useState<User[]>([])
  const [filteredUsers, setFilteredUsers] = useState<User[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedUser, setSelectedUser] = useState<User | null>(null)
  const [showCreateUser, setShowCreateUser] = useState(false)
  const [systemStats, setSystemStats] = useState<any>(null)
  const [filters, setFilters] = useState({
    role: '',
    status: '',
    search: ''
  })

  const [newUser, setNewUser] = useState({
    email: '',
    full_name: '',
    role: 'analyst' as 'admin' | 'analyst' | 'viewer',
    password: '',
    confirmPassword: ''
  })

  // Load users and system stats
  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true)
        const [usersResponse, statsResponse] = await Promise.all([
          apiClient.getUsers({ limit: 100 }),
          apiClient.getSystemStats()
        ])
        setUsers(usersResponse.items)
        setSystemStats(statsResponse)
      } catch (error) {
        console.error('Failed to load admin data:', error)
      } finally {
        setLoading(false)
      }
    }

    loadData()
  }, [])

  // Apply filters
  useEffect(() => {
    let filtered = [...users]

    if (filters.role) {
      filtered = filtered.filter(u => u.role === filters.role)
    }
    if (filters.status) {
      filtered = filtered.filter(u => u.status === filters.status)
    }
    if (filters.search) {
      const search = filters.search.toLowerCase()
      filtered = filtered.filter(u => 
        u.email.toLowerCase().includes(search) ||
        (u.full_name && u.full_name.toLowerCase().includes(search))
      )
    }

    // Sort by creation date (newest first)
    filtered.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())

    setFilteredUsers(filtered)
  }, [users, filters])

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (newUser.password !== newUser.confirmPassword) {
      alert('Passwords do not match')
      return
    }

    try {
      const createdUser = await apiClient.createUser({
        email: newUser.email,
        full_name: newUser.full_name,
        role: newUser.role,
        password: newUser.password
      })

      setUsers(prev => [createdUser, ...prev])
      setShowCreateUser(false)
      setNewUser({
        email: '',
        full_name: '',
        role: 'analyst',
        password: '',
        confirmPassword: ''
      })
    } catch (error) {
      console.error('Failed to create user:', error)
      alert('Failed to create user')
    }
  }

  const handleUpdateUserStatus = async (userId: string, status: string) => {
    try {
      await apiClient.updateUser(userId, { status: status as any })
      setUsers(prev => prev.map(u => 
        u.id === userId ? { ...u, status: status as any } : u
      ))
      if (selectedUser?.id === userId) {
        setSelectedUser(prev => prev ? { ...prev, status: status as any } : null)
      }
    } catch (error) {
      console.error('Failed to update user status:', error)
    }
  }

  const handleDeleteUser = async (userId: string) => {
    if (window.confirm('Are you sure you want to delete this user? This action cannot be undone.')) {
      try {
        await apiClient.deleteUser(userId)
        setUsers(prev => prev.filter(u => u.id !== userId))
        if (selectedUser?.id === userId) {
          setSelectedUser(null)
        }
      } catch (error) {
        console.error('Failed to delete user:', error)
        alert('Failed to delete user')
      }
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-dark-50 flex items-center justify-center">
        <div className="flex items-center space-x-2">
          <RefreshCw className="w-6 h-6 text-cyber-green animate-spin" />
          <span className="text-white">Loading admin panel...</span>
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
              <h1 className="text-3xl font-bold text-white mb-2">System Administration</h1>
              <p className="text-dark-500">Manage users, system settings, and platform security</p>
            </div>
            <button
              onClick={() => setShowCreateUser(true)}
              className="flex items-center space-x-2 px-6 py-3 bg-cyber-green text-dark-50 font-semibold rounded-lg hover:bg-cyber-green/80 transition-colors"
            >
              <Plus className="w-5 h-5" />
              <span>Add User</span>
            </button>
          </div>

          {/* System Stats */}
          {systemStats && (
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
              <div className="terminal-border rounded-lg p-4 bg-dark-100">
                <div className="flex items-center space-x-3">
                  <Users className="w-8 h-8 text-cyber-blue" />
                  <div>
                    <p className="text-2xl font-bold text-white font-mono">{systemStats.total_users}</p>
                    <p className="text-dark-400 text-sm">Total Users</p>
                  </div>
                </div>
              </div>
              <div className="terminal-border rounded-lg p-4 bg-dark-100">
                <div className="flex items-center space-x-3">
                  <UserCheck className="w-8 h-8 text-green-400" />
                  <div>
                    <p className="text-2xl font-bold text-white font-mono">{systemStats.active_users}</p>
                    <p className="text-dark-400 text-sm">Active Users</p>
                  </div>
                </div>
              </div>
              <div className="terminal-border rounded-lg p-4 bg-dark-100">
                <div className="flex items-center space-x-3">
                  <AlertTriangle className="w-8 h-8 text-red-400" />
                  <div>
                    <p className="text-2xl font-bold text-white font-mono">{systemStats.total_threats}</p>
                    <p className="text-dark-400 text-sm">Total Threats</p>
                  </div>
                </div>
              </div>
              <div className="terminal-border rounded-lg p-4 bg-dark-100">
                <div className="flex items-center space-x-3">
                  <Activity className="w-8 h-8 text-cyber-green" />
                  <div>
                    <p className="text-2xl font-bold text-white font-mono">
                      {systemStats.system_health?.performance_score || 0}%
                    </p>
                    <p className="text-dark-400 text-sm">System Health</p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Filters */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="relative">
              <Search className="absolute left-3 top-3 w-4 h-4 text-dark-400" />
              <input
                type="text"
                placeholder="Search users..."
                value={filters.search}
                onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
                className="w-full pl-10 pr-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white placeholder-dark-400 focus:border-cyber-green focus:outline-none"
              />
            </div>
            <select
              value={filters.role}
              onChange={(e) => setFilters(prev => ({ ...prev, role: e.target.value }))}
              className="px-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
            >
              <option value="">All Roles</option>
              <option value="admin">Admin</option>
              <option value="analyst">Analyst</option>
              <option value="viewer">Viewer</option>
            </select>
            <select
              value={filters.status}
              onChange={(e) => setFilters(prev => ({ ...prev, status: e.target.value }))}
              className="px-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
            >
              <option value="">All Statuses</option>
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
              <option value="suspended">Suspended</option>
            </select>
          </div>

          {/* Users Management */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
            <div className="xl:col-span-2">
              <div className="terminal-border rounded-lg p-6 bg-dark-100">
                <h2 className="text-xl font-semibold text-white mb-4">
                  Users ({filteredUsers.length})
                </h2>

                <div className="space-y-4 max-h-[600px] overflow-y-auto">
                  <AnimatePresence>
                    {filteredUsers.map((user, index) => {
                      const RoleIcon = roleIcons[user.role]
                      return (
                        <motion.div
                          key={user.id}
                          initial={{ opacity: 0, y: 20 }}
                          animate={{ opacity: 1, y: 0 }}
                          exit={{ opacity: 0, y: -20 }}
                          transition={{ delay: index * 0.05 }}
                          className={`p-4 rounded-lg border cursor-pointer transition-all duration-300 ${
                            selectedUser?.id === user.id 
                              ? 'border-cyber-green bg-dark-50 cyber-glow' 
                              : 'border-dark-300 bg-dark-200 hover:border-cyber-green/50'
                          }`}
                          onClick={() => setSelectedUser(user)}
                        >
                          <div className="flex items-center justify-between mb-2">
                            <div className="flex items-center space-x-3">
                              <RoleIcon className="w-5 h-5 text-cyber-blue" />
                              <div>
                                <span className="text-white font-medium">{user.full_name || user.email}</span>
                                {user.full_name && (
                                  <p className="text-dark-400 text-sm">{user.email}</p>
                                )}
                              </div>
                            </div>
                            <div className="flex items-center space-x-2">
                              <span className={`px-2 py-1 rounded-full text-xs font-medium border ${roleColors[user.role]}`}>
                                {user.role.toUpperCase()}
                              </span>
                              <span className={`px-2 py-1 rounded-full text-xs font-medium border ${statusColors[user.status]}`}>
                                {user.status.toUpperCase()}
                              </span>
                            </div>
                          </div>
                          <div className="flex items-center justify-between text-xs text-dark-400">
                            <span>Created {new Date(user.created_at).toLocaleDateString()}</span>
                            {user.last_login && (
                              <span>Last login {new Date(user.last_login).toLocaleDateString()}</span>
                            )}
                          </div>
                        </motion.div>
                      )
                    })}
                  </AnimatePresence>
                  
                  {filteredUsers.length === 0 && (
                    <div className="text-center py-8">
                      <Users className="w-12 h-12 text-dark-400 mx-auto mb-4" />
                      <p className="text-dark-400">No users found matching your criteria</p>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* User Details */}
            <div>
              <AnimatePresence mode="wait">
                {selectedUser ? (
                  <motion.div
                    key={selectedUser.id}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -20 }}
                    className="terminal-border rounded-lg p-6 bg-dark-100"
                  >
                    <h3 className="text-lg font-semibold text-white mb-4">User Details</h3>

                    <div className="space-y-4">
                      <div>
                        <label className="text-sm text-dark-400">Email</label>
                        <p className="text-white">{selectedUser.email}</p>
                      </div>

                      {selectedUser.full_name && (
                        <div>
                          <label className="text-sm text-dark-400">Full Name</label>
                          <p className="text-white">{selectedUser.full_name}</p>
                        </div>
                      )}

                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="text-sm text-dark-400">Role</label>
                          <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium border ${roleColors[selectedUser.role]}`}>
                            {selectedUser.role.toUpperCase()}
                          </span>
                        </div>
                        <div>
                          <label className="text-sm text-dark-400">Status</label>
                          <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium border ${statusColors[selectedUser.status]}`}>
                            {selectedUser.status.toUpperCase()}
                          </span>
                        </div>
                      </div>

                      <div>
                        <label className="text-sm text-dark-400">Created</label>
                        <p className="text-white font-mono">{new Date(selectedUser.created_at).toLocaleString()}</p>
                      </div>

                      {selectedUser.last_login && (
                        <div>
                          <label className="text-sm text-dark-400">Last Login</label>
                          <p className="text-white font-mono">{new Date(selectedUser.last_login).toLocaleString()}</p>
                        </div>
                      )}

                      {selectedUser.permissions && selectedUser.permissions.length > 0 && (
                        <div>
                          <label className="text-sm text-dark-400 block mb-2">Permissions</label>
                          <div className="flex flex-wrap gap-2">
                            {selectedUser.permissions.map((permission, index) => (
                              <span key={index} className="px-2 py-1 bg-dark-200 text-dark-300 text-xs rounded-full">
                                {permission}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Action Buttons */}
                      <div className="space-y-2 pt-4 border-t border-dark-300">
                        <div>
                          <label className="text-sm text-dark-400 block mb-2">Change Status</label>
                          <select
                            value={selectedUser.status}
                            onChange={(e) => handleUpdateUserStatus(selectedUser.id, e.target.value)}
                            className="w-full px-3 py-2 bg-dark-200 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
                          >
                            <option value="active">Active</option>
                            <option value="inactive">Inactive</option>
                            <option value="suspended">Suspended</option>
                          </select>
                        </div>
                        
                        <button
                          onClick={() => handleDeleteUser(selectedUser.id)}
                          className="w-full flex items-center justify-center space-x-2 px-4 py-2 bg-red-400/10 text-red-400 border border-red-400/20 rounded-lg hover:bg-red-400/20 transition-colors"
                        >
                          <Trash2 className="w-4 h-4" />
                          <span>Delete User</span>
                        </button>
                      </div>
                    </div>
                  </motion.div>
                ) : (
                  <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    className="terminal-border rounded-lg p-6 bg-dark-100 text-center"
                  >
                    <Users className="w-12 h-12 text-dark-400 mx-auto mb-4" />
                    <p className="text-dark-400">Select a user to view details</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>
      </div>

      {/* Create User Modal */}
      <AnimatePresence>
        {showCreateUser && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4"
            onClick={() => setShowCreateUser(false)}
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="terminal-border rounded-lg p-6 bg-dark-100 w-full max-w-md"
              onClick={(e) => e.stopPropagation()}
            >
              <h3 className="text-xl font-semibold text-white mb-4">Create New User</h3>
              
              <form onSubmit={handleCreateUser} className="space-y-4">
                <div>
                  <label className="block text-sm text-dark-400 mb-1">Email</label>
                  <input
                    type="email"
                    value={newUser.email}
                    onChange={(e) => setNewUser(prev => ({ ...prev, email: e.target.value }))}
                    className="w-full px-3 py-2 bg-dark-200 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
                    required
                  />
                </div>

                <div>
                  <label className="block text-sm text-dark-400 mb-1">Full Name</label>
                  <input
                    type="text"
                    value={newUser.full_name}
                    onChange={(e) => setNewUser(prev => ({ ...prev, full_name: e.target.value }))}
                    className="w-full px-3 py-2 bg-dark-200 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block text-sm text-dark-400 mb-1">Role</label>
                  <select
                    value={newUser.role}
                    onChange={(e) => setNewUser(prev => ({ ...prev, role: e.target.value as any }))}
                    className="w-full px-3 py-2 bg-dark-200 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
                  >
                    <option value="viewer">Viewer</option>
                    <option value="analyst">Analyst</option>
                    <option value="admin">Admin</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm text-dark-400 mb-1">Password</label>
                  <input
                    type="password"
                    value={newUser.password}
                    onChange={(e) => setNewUser(prev => ({ ...prev, password: e.target.value }))}
                    className="w-full px-3 py-2 bg-dark-200 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
                    required
                    minLength={8}
                  />
                </div>

                <div>
                  <label className="block text-sm text-dark-400 mb-1">Confirm Password</label>
                  <input
                    type="password"
                    value={newUser.confirmPassword}
                    onChange={(e) => setNewUser(prev => ({ ...prev, confirmPassword: e.target.value }))}
                    className="w-full px-3 py-2 bg-dark-200 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
                    required
                  />
                </div>

                <div className="flex justify-end space-x-2 pt-4">
                  <button
                    type="button"
                    onClick={() => setShowCreateUser(false)}
                    className="px-4 py-2 text-dark-400 hover:text-white transition-colors"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    className="px-4 py-2 bg-cyber-green text-dark-50 rounded-lg hover:bg-cyber-green/80 transition-colors"
                  >
                    Create User
                  </button>
                </div>
              </form>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}