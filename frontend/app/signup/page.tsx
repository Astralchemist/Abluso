'use client'

import React, { useState } from 'react'
import { motion } from 'framer-motion'
import { 
  Shield, 
  Eye, 
  EyeOff, 
  User, 
  Mail, 
  Lock, 
  Building, 
  CheckCircle, 
  AlertTriangle,
  ArrowLeft 
} from 'lucide-react'
import { useRouter } from 'next/navigation'

interface SignupForm {
  fullName: string
  email: string
  organization: string
  role: string
  password: string
  confirmPassword: string
  agreedToTerms: boolean
}

export default function SignupPage() {
  const [formData, setFormData] = useState<SignupForm>({
    fullName: '',
    email: '',
    organization: '',
    role: 'analyst',
    password: '',
    confirmPassword: '',
    agreedToTerms: false
  })
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [errors, setErrors] = useState<Partial<SignupForm>>({})
  const router = useRouter()

  const roles = [
    { value: 'analyst', label: 'SOC Analyst' },
    { value: 'senior_analyst', label: 'Senior Analyst' },
    { value: 'threat_hunter', label: 'Threat Hunter' },
    { value: 'incident_responder', label: 'Incident Responder' },
    { value: 'security_engineer', label: 'Security Engineer' },
    { value: 'team_lead', label: 'Team Lead' }
  ]

  const validateForm = (): boolean => {
    const newErrors: Partial<SignupForm> = {}

    if (!formData.fullName.trim()) {
      newErrors.fullName = 'Full name is required'
    }

    if (!formData.email.trim()) {
      newErrors.email = 'Email is required'
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Invalid email format'
    }

    if (!formData.organization.trim()) {
      newErrors.organization = 'Organization is required'
    }

    if (!formData.password) {
      newErrors.password = 'Password is required'
    } else if (formData.password.length < 8) {
      newErrors.password = 'Password must be at least 8 characters'
    }

    if (formData.password !== formData.confirmPassword) {
      newErrors.confirmPassword = 'Passwords do not match'
    }

    if (!formData.agreedToTerms) {
      newErrors.agreedToTerms = 'You must agree to the terms of service'
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSignup = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!validateForm()) return

    setLoading(true)

    try {
      // Simulate API call
      await new Promise(resolve => setTimeout(resolve, 2000))
      
      // For demo purposes, redirect to login
      router.push('/login?message=Account created successfully. Please sign in.')
    } catch (error) {
      console.error('Signup failed:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleInputChange = (field: keyof SignupForm, value: string | boolean) => {
    setFormData(prev => ({ ...prev, [field]: value }))
    if (errors[field]) {
      setErrors(prev => ({ ...prev, [field]: undefined }))
    }
  }

  return (
    <div className="auth-container">
      <div className="w-full max-w-lg relative z-10">
        {/* Back to Login */}
        <button
          onClick={() => router.push('/login')}
          className="flex items-center space-x-2 text-muted hover:text-accent transition-colors mb-6"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Login</span>
        </button>

        {/* Signup Form */}
        <div className="premium-form">
          {/* Header */}
          <div className="text-center mb-8">
            <motion.div 
              className="flex items-center justify-center mb-4"
              animate={{ 
                scale: [1, 1.02, 1],
              }}
              transition={{ 
                duration: 3, 
                repeat: Infinity,
                ease: "easeInOut"
              }}
            >
              <Shield className="w-12 h-12 text-accent mr-3" />
              <div>
                <h1 className="text-3xl font-bold text-white">ABLUSO</h1>
                <p className="text-xs text-accent font-bold tracking-wider">SOC ANALYST REGISTRATION</p>
              </div>
            </motion.div>
            <p className="text-muted">Join the advanced security operations platform</p>
          </div>

          {/* Signup Form */}
          <form onSubmit={handleSignup} className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Full Name */}
              <div className="relative">
                <div className="flex items-center space-x-2 mb-2">
                  <User className="w-4 h-4 text-primary-steel" />
                  <label className="form-label">Full Name</label>
                </div>
                <input
                  type="text"
                  value={formData.fullName}
                  onChange={(e) => handleInputChange('fullName', e.target.value)}
                  className={`form-input ${
                    errors.fullName ? 'border-red-500' : ''
                  }`}
                  placeholder="Enter your full name"
                  required
                />
                {errors.fullName && (
                  <p className="text-alert-critical text-xs mt-1 flex items-center">
                    <AlertTriangle className="w-3 h-3 mr-1" />
                    {errors.fullName}
                  </p>
                )}
              </div>

              {/* Organization */}
              <div className="relative">
                <div className="flex items-center space-x-2 mb-2">
                  <Building className="w-4 h-4 text-primary-steel" />
                  <label className="form-label">Organization</label>
                </div>
                <input
                  type="text"
                  value={formData.organization}
                  onChange={(e) => handleInputChange('organization', e.target.value)}
                  className={`form-input ${
                    errors.organization ? 'border-red-500' : ''
                  }`}
                  placeholder="Company/Organization"
                  required
                />
                {errors.organization && (
                  <p className="text-alert-critical text-xs mt-1 flex items-center">
                    <AlertTriangle className="w-3 h-3 mr-1" />
                    {errors.organization}
                  </p>
                )}
              </div>
            </div>

            {/* Email */}
            <div className="relative">
              <div className="flex items-center space-x-2 mb-2">
                <Mail className="w-4 h-4 text-primary-steel" />
                <label className="form-label">Email Address</label>
              </div>
              <input
                type="email"
                value={formData.email}
                onChange={(e) => handleInputChange('email', e.target.value)}
                className={`form-input ${
                  errors.email ? 'border-red-500' : ''
                }`}
                placeholder="analyst@organization.com"
                required
              />
              {errors.email && (
                <p className="text-alert-critical text-xs mt-1 flex items-center">
                  <AlertTriangle className="w-3 h-3 mr-1" />
                  {errors.email}
                </p>
              )}
            </div>

            {/* Role Selection */}
            <div className="relative">
              <div className="flex items-center space-x-2 mb-2">
                <Shield className="w-4 h-4 text-primary-steel" />
                <label className="text-sm font-medium text-primary-steel">Security Role</label>
              </div>
              <select
                value={formData.role}
                onChange={(e) => handleInputChange('role', e.target.value)}
                className="w-full px-4 py-3 bg-midnight-graphite border border-primary-steel/30 rounded-lg text-primary-frost focus:border-primary-arctic focus:outline-none transition-colors"
              >
                {roles.map(role => (
                  <option key={role.value} value={role.value} className="bg-midnight-graphite">
                    {role.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Password */}
              <div className="relative">
                <div className="flex items-center space-x-2 mb-2">
                  <Lock className="w-4 h-4 text-primary-steel" />
                  <label className="text-sm font-medium text-primary-steel">Password</label>
                </div>
                <div className="relative">
                  <input
                    type={showPassword ? 'text' : 'password'}
                    value={formData.password}
                    onChange={(e) => handleInputChange('password', e.target.value)}
                    className={`w-full px-4 py-3 bg-transparent border-b-2 ${
                      errors.password 
                        ? 'border-alert-critical' 
                        : 'border-primary-steel/30 focus:border-primary-arctic'
                    } text-primary-frost placeholder-primary-steel/50 focus:outline-none transition-colors pr-10`}
                    placeholder="Secure password"
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="absolute right-2 top-1/2 transform -translate-y-1/2 text-primary-steel hover:text-primary-arctic transition-colors"
                  >
                    {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
                {errors.password && (
                  <p className="text-alert-critical text-xs mt-1 flex items-center">
                    <AlertTriangle className="w-3 h-3 mr-1" />
                    {errors.password}
                  </p>
                )}
              </div>

              {/* Confirm Password */}
              <div className="relative">
                <div className="flex items-center space-x-2 mb-2">
                  <Lock className="w-4 h-4 text-primary-steel" />
                  <label className="text-sm font-medium text-primary-steel">Confirm Password</label>
                </div>
                <div className="relative">
                  <input
                    type={showConfirmPassword ? 'text' : 'password'}
                    value={formData.confirmPassword}
                    onChange={(e) => handleInputChange('confirmPassword', e.target.value)}
                    className={`w-full px-4 py-3 bg-transparent border-b-2 ${
                      errors.confirmPassword 
                        ? 'border-alert-critical' 
                        : 'border-primary-steel/30 focus:border-primary-arctic'
                    } text-primary-frost placeholder-primary-steel/50 focus:outline-none transition-colors pr-10`}
                    placeholder="Confirm password"
                    required
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                    className="absolute right-2 top-1/2 transform -translate-y-1/2 text-primary-steel hover:text-primary-arctic transition-colors"
                  >
                    {showConfirmPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
                {errors.confirmPassword && (
                  <p className="text-alert-critical text-xs mt-1 flex items-center">
                    <AlertTriangle className="w-3 h-3 mr-1" />
                    {errors.confirmPassword}
                  </p>
                )}
              </div>
            </div>

            {/* Terms Agreement */}
            <div className="flex items-start space-x-3">
              <input
                type="checkbox"
                id="terms"
                checked={formData.agreedToTerms}
                onChange={(e) => handleInputChange('agreedToTerms', e.target.checked)}
                className="w-4 h-4 mt-1 text-primary-arctic bg-transparent border-2 border-primary-steel/30 rounded focus:ring-primary-arctic focus:ring-2"
              />
              <label htmlFor="terms" className="text-sm text-primary-steel leading-relaxed">
                I agree to the <button type="button" className="text-primary-arctic hover:underline">Terms of Service</button> and{' '}
                <button type="button" className="text-primary-arctic hover:underline">Privacy Policy</button>, 
                and acknowledge that this platform is for authorized security personnel only.
              </label>
            </div>
            {errors.agreedToTerms && (
              <p className="text-alert-critical text-xs flex items-center">
                <AlertTriangle className="w-3 h-3 mr-1" />
                {errors.agreedToTerms}
              </p>
            )}

            {/* Submit Button */}
            <motion.button
              type="submit"
              disabled={loading}
              className={`w-full btn ${
                loading ? 'opacity-50 cursor-not-allowed' : ''
              }`}
              whileHover={!loading ? { scale: 1.02 } : {}}
              whileTap={!loading ? { scale: 0.98 } : {}}
            >
              {loading ? (
                <div className="flex items-center justify-center">
                  <motion.div 
                    className="w-5 h-5 border-2 border-primary-steel border-t-transparent rounded-full mr-3"
                    animate={{ rotate: 360 }}
                    transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
                  />
                  CREATING ACCOUNT...
                </div>
              ) : (
                <div className="flex items-center justify-center space-x-2">
                  <CheckCircle className="w-5 h-5" />
                  <span>CREATE SOC ACCOUNT</span>
                </div>
              )}
            </motion.button>
          </form>

          {/* Login Link */}
          <div className="mt-8 text-center">
            <p className="text-primary-steel">
              Already have an account?{' '}
              <button
                onClick={() => router.push('/login')}
                className="text-primary-arctic hover:underline font-medium"
              >
                Sign in here
              </button>
            </p>
          </div>
        </div>

        {/* Security Notice */}
        <div className="text-center mt-8">
          <div className="premium-form py-4">
            <div className="flex items-center justify-center space-x-2 mb-2">
              <Shield className="w-4 h-4 text-accent" />
              <span className="text-xs font-bold text-accent">REGISTRATION NOTICE</span>
            </div>
            <p className="text-xs text-muted leading-relaxed">
              Account registration requires administrative approval.<br />
              You will receive email confirmation once your access has been validated.
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}