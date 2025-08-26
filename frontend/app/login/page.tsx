'use client'

import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { Terminal, Eye, EyeOff, Shield, Zap } from 'lucide-react'
import { useAuth } from '@/lib/auth'
import { useRouter } from 'next/navigation'

export default function LoginPage() {
  const [credentials, setCredentials] = useState({ username: '', password: '' })
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const { login } = useAuth()
  const router = useRouter()

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)

    try {
      const success = await login(credentials.username, credentials.password)
      if (success) {
        router.push('/dashboard')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-container">
      <div className="w-full max-w-md relative z-10">
        {/* Premium Login Form */}
        <div className="premium-form">
          {/* Header */}
          <div className="text-center mb-8">
            <div className="flex items-center justify-center mb-4">
              <Shield className="w-12 h-12 text-accent mr-3" />
              <div>
                <h1 className="text-3xl font-bold text-white">ABLUSO</h1>
                <p className="text-xs text-accent font-bold tracking-wider">SECURITY OPERATIONS CENTER</p>
              </div>
            </div>
            <p className="text-muted">Secure access to SOC platform</p>
          </div>

          {/* Login Form */}
          <form onSubmit={handleLogin} className="space-y-6">
            <div>
              <label className="form-label">Username</label>
              <input
                type="text"
                value={credentials.username}
                onChange={(e) => setCredentials(prev => ({ ...prev, username: e.target.value }))}
                className="form-input"
                placeholder="Enter your username"
                required
              />
            </div>

            <div>
              <label className="form-label">Password</label>
              <div className="relative">
                <input
                  type={showPassword ? 'text' : 'password'}
                  value={credentials.password}
                  onChange={(e) => setCredentials(prev => ({ ...prev, password: e.target.value }))}
                  className="form-input pr-12"
                  placeholder="Enter your password"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute right-3 top-1/2 transform -translate-y-1/2 text-muted hover:text-white"
                >
                  {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                </button>
              </div>
            </div>

            <div className="flex items-center">
              <input 
                type="checkbox" 
                id="remember" 
                className="mr-2"
              />
              <label htmlFor="remember" className="text-sm text-muted">
                Remember this device
              </label>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full btn"
            >
              {loading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          {/* Additional Links */}
          <div className="mt-6 text-center space-x-6 text-sm">
            <button className="text-muted hover:text-accent transition-colors">
              Forgot Password?
            </button>
            <span className="text-muted">|</span>
            <button className="text-muted hover:text-accent transition-colors">
              Need Help?
            </button>
          </div>

          {/* Demo Credentials */}
          <div className="mt-8 p-4 bg-background rounded-lg border border-gray-600">
            <h3 className="text-sm font-bold text-white mb-3">Demo Credentials</h3>
            <div className="space-y-2 text-xs">
              <div className="flex justify-between">
                <span className="text-muted">Admin:</span>
                <span className="text-white">admin@soc.local / admin123</span>
              </div>
              <div className="flex justify-between">
                <span className="text-muted">Analyst:</span>
                <span className="text-white">analyst@soc.local / analyst123</span>
              </div>
            </div>
          </div>
        </div>

        {/* Security Notice */}
        <div className="text-center mt-6">
          <div className="premium-form py-4">
            <div className="flex items-center justify-center space-x-2 mb-2">
              <Shield className="w-4 h-4 text-accent" />
              <span className="text-xs font-bold text-accent">SECURITY NOTICE</span>
            </div>
            <p className="text-xs text-muted">
              All access attempts are logged and monitored.<br />
              Unauthorized access is strictly prohibited.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}