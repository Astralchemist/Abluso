'use client'

import React, { useState, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { 
  FileText, 
  Upload, 
  Download, 
  Trash2, 
  Shield, 
  AlertTriangle,
  Search,
  Filter,
  Eye,
  Lock,
  Unlock,
  RefreshCw,
  Archive,
  FileCheck,
  FileX,
  Zap,
  Database
} from 'lucide-react'
import Navbar from '@/components/Navbar'
import { apiClient, FileMetadata } from '@/lib/api'

const fileTypeIcons = {
  threat_sample: Shield,
  config: FileText,
  report: FileCheck,
  backup: Archive
}

const fileTypeColors = {
  threat_sample: 'text-red-400 bg-red-400/10 border-red-400/20',
  config: 'text-blue-400 bg-blue-400/10 border-blue-400/20',
  report: 'text-green-400 bg-green-400/10 border-green-400/20',
  backup: 'text-purple-400 bg-purple-400/10 border-purple-400/20'
}

const statusIcons = {
  uploaded: Upload,
  scanning: RefreshCw,
  clean: FileCheck,
  infected: FileX,
  quarantined: Lock,
  deleted: Trash2,
  failed: AlertTriangle
}

const statusColors = {
  uploaded: 'text-blue-400',
  scanning: 'text-yellow-400 animate-spin',
  clean: 'text-green-400',
  infected: 'text-red-400',
  quarantined: 'text-orange-400',
  deleted: 'text-gray-400',
  failed: 'text-red-400'
}

export default function FilesPage() {
  const [files, setFiles] = useState<FileMetadata[]>([])
  const [filteredFiles, setFilteredFiles] = useState<FileMetadata[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedFile, setSelectedFile] = useState<FileMetadata | null>(null)
  const [showUpload, setShowUpload] = useState(false)
  const [filters, setFilters] = useState({
    file_type: '',
    status: '',
    search: ''
  })
  const [dragActive, setDragActive] = useState(false)
  const [uploadProgress, setUploadProgress] = useState<{ [key: string]: number }>({})

  // Load files
  const loadFiles = useCallback(async () => {
    try {
      setLoading(true)
      const response = await apiClient.getFiles({ limit: 100 })
      setFiles(response.items)
    } catch (error) {
      console.error('Failed to load files:', error)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    loadFiles()
  }, [loadFiles])

  // Apply filters
  useEffect(() => {
    let filtered = [...files]

    if (filters.file_type) {
      filtered = filtered.filter(f => f.file_type === filters.file_type)
    }
    if (filters.status) {
      filtered = filtered.filter(f => f.status === filters.status)
    }
    if (filters.search) {
      const search = filters.search.toLowerCase()
      filtered = filtered.filter(f => 
        f.original_filename.toLowerCase().includes(search) ||
        (f.description && f.description.toLowerCase().includes(search)) ||
        (f.tags && f.tags.some(tag => tag.toLowerCase().includes(search)))
      )
    }

    // Sort by upload date (newest first)
    filtered.sort((a, b) => new Date(b.uploaded_at).getTime() - new Date(a.uploaded_at).getTime())

    setFilteredFiles(filtered)
  }, [files, filters])

  // Handle file upload
  const handleFileUpload = async (uploadFiles: FileList, fileType: string = 'threat_sample') => {
    for (let i = 0; i < uploadFiles.length; i++) {
      const file = uploadFiles[i]
      const fileId = `${file.name}-${Date.now()}`
      
      try {
        setUploadProgress(prev => ({ ...prev, [fileId]: 0 }))
        
        // Simulate progress for demo (in real implementation, you'd use XMLHttpRequest or similar)
        const progressInterval = setInterval(() => {
          setUploadProgress(prev => {
            const current = prev[fileId] || 0
            if (current >= 90) {
              clearInterval(progressInterval)
              return prev
            }
            return { ...prev, [fileId]: current + 10 }
          })
        }, 200)

        const uploadedFile = await apiClient.uploadFile(file, fileType, `Uploaded via web interface`)
        
        clearInterval(progressInterval)
        setUploadProgress(prev => ({ ...prev, [fileId]: 100 }))
        
        // Add to files list
        setFiles(prev => [uploadedFile, ...prev])
        
        // Remove progress after delay
        setTimeout(() => {
          setUploadProgress(prev => {
            const { [fileId]: removed, ...rest } = prev
            return rest
          })
        }, 2000)
        
      } catch (error) {
        console.error('Upload failed:', error)
        setUploadProgress(prev => {
          const { [fileId]: removed, ...rest } = prev
          return rest
        })
      }
    }
  }

  // Handle drag and drop
  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true)
    } else if (e.type === 'dragleave') {
      setDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files)
    }
  }

  // File actions
  const handleDeleteFile = async (fileId: string) => {
    if (window.confirm('Are you sure you want to delete this file?')) {
      try {
        await apiClient.deleteFile(fileId)
        setFiles(prev => prev.filter(f => f.id !== fileId))
        if (selectedFile?.id === fileId) {
          setSelectedFile(null)
        }
      } catch (error) {
        console.error('Failed to delete file:', error)
      }
    }
  }

  const handleQuarantineFile = async (fileId: string) => {
    try {
      await apiClient.quarantineFile(fileId, 'Manually quarantined by analyst')
      setFiles(prev => prev.map(f => 
        f.id === fileId ? { ...f, status: 'quarantined' as any } : f
      ))
      if (selectedFile?.id === fileId) {
        setSelectedFile(prev => prev ? { ...prev, status: 'quarantined' as any } : null)
      }
    } catch (error) {
      console.error('Failed to quarantine file:', error)
    }
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 B'
    const k = 1024
    const sizes = ['B', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-dark-50 flex items-center justify-center">
        <div className="flex items-center space-x-2">
          <RefreshCw className="w-6 h-6 text-cyber-green animate-spin" />
          <span className="text-white">Loading files...</span>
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
              <h1 className="text-3xl font-bold text-white mb-2">File Analysis Center</h1>
              <p className="text-dark-500">Upload, analyze, and manage security files and samples</p>
            </div>
            <button
              onClick={() => setShowUpload(true)}
              className="flex items-center space-x-2 px-6 py-3 bg-cyber-green text-dark-50 font-semibold rounded-lg hover:bg-cyber-green/80 transition-colors"
            >
              <Upload className="w-5 h-5" />
              <span>Upload Files</span>
            </button>
          </div>

          {/* File Stats */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-8">
            <div className="terminal-border rounded-lg p-4 bg-dark-100">
              <div className="flex items-center space-x-3">
                <Database className="w-8 h-8 text-cyber-blue" />
                <div>
                  <p className="text-2xl font-bold text-white font-mono">{files.length}</p>
                  <p className="text-dark-400 text-sm">Total Files</p>
                </div>
              </div>
            </div>
            <div className="terminal-border rounded-lg p-4 bg-dark-100">
              <div className="flex items-center space-x-3">
                <Shield className="w-8 h-8 text-red-400" />
                <div>
                  <p className="text-2xl font-bold text-white font-mono">
                    {files.filter(f => f.file_type === 'threat_sample').length}
                  </p>
                  <p className="text-dark-400 text-sm">Threat Samples</p>
                </div>
              </div>
            </div>
            <div className="terminal-border rounded-lg p-4 bg-dark-100">
              <div className="flex items-center space-x-3">
                <Lock className="w-8 h-8 text-orange-400" />
                <div>
                  <p className="text-2xl font-bold text-white font-mono">
                    {files.filter(f => f.status === 'quarantined').length}
                  </p>
                  <p className="text-dark-400 text-sm">Quarantined</p>
                </div>
              </div>
            </div>
            <div className="terminal-border rounded-lg p-4 bg-dark-100">
              <div className="flex items-center space-x-3">
                <RefreshCw className="w-8 h-8 text-yellow-400" />
                <div>
                  <p className="text-2xl font-bold text-white font-mono">
                    {files.filter(f => f.status === 'scanning').length}
                  </p>
                  <p className="text-dark-400 text-sm">Scanning</p>
                </div>
              </div>
            </div>
          </div>

          {/* Filters */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="relative">
              <Search className="absolute left-3 top-3 w-4 h-4 text-dark-400" />
              <input
                type="text"
                placeholder="Search files..."
                value={filters.search}
                onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
                className="w-full pl-10 pr-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white placeholder-dark-400 focus:border-cyber-green focus:outline-none"
              />
            </div>
            <select
              value={filters.file_type}
              onChange={(e) => setFilters(prev => ({ ...prev, file_type: e.target.value }))}
              className="px-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
            >
              <option value="">All Types</option>
              <option value="threat_sample">Threat Samples</option>
              <option value="config">Configuration Files</option>
              <option value="report">Reports</option>
              <option value="backup">Backups</option>
            </select>
            <select
              value={filters.status}
              onChange={(e) => setFilters(prev => ({ ...prev, status: e.target.value }))}
              className="px-4 py-2 bg-dark-100 border border-dark-300 rounded-lg text-white focus:border-cyber-green focus:outline-none"
            >
              <option value="">All Statuses</option>
              <option value="uploaded">Uploaded</option>
              <option value="scanning">Scanning</option>
              <option value="clean">Clean</option>
              <option value="infected">Infected</option>
              <option value="quarantined">Quarantined</option>
            </select>
          </div>

          {/* Files List */}
          <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
            <div className="xl:col-span-2">
              <div className="terminal-border rounded-lg p-6 bg-dark-100">
                <h2 className="text-xl font-semibold text-white mb-4">
                  Files ({filteredFiles.length})
                </h2>

                <div className="space-y-4 max-h-[600px] overflow-y-auto">
                  <AnimatePresence>
                    {filteredFiles.map((file, index) => {
                      const FileTypeIcon = fileTypeIcons[file.file_type]
                      const StatusIcon = statusIcons[file.status]
                      return (
                        <motion.div
                          key={file.id}
                          initial={{ opacity: 0, y: 20 }}
                          animate={{ opacity: 1, y: 0 }}
                          exit={{ opacity: 0, y: -20 }}
                          transition={{ delay: index * 0.05 }}
                          className={`p-4 rounded-lg border cursor-pointer transition-all duration-300 ${
                            selectedFile?.id === file.id 
                              ? 'border-cyber-green bg-dark-50 cyber-glow' 
                              : 'border-dark-300 bg-dark-200 hover:border-cyber-green/50'
                          }`}
                          onClick={() => setSelectedFile(file)}
                        >
                          <div className="flex items-center justify-between mb-2">
                            <div className="flex items-center space-x-3">
                              <FileTypeIcon className="w-5 h-5 text-cyber-blue" />
                              <span className="text-white font-medium truncate max-w-[200px]">
                                {file.original_filename}
                              </span>
                              <span className={`px-2 py-1 rounded-full text-xs font-medium border ${fileTypeColors[file.file_type]}`}>
                                {file.file_type.replace('_', ' ').toUpperCase()}
                              </span>
                            </div>
                            <div className="flex items-center space-x-2">
                              <StatusIcon className={`w-4 h-4 ${statusColors[file.status]}`} />
                              <span className="text-dark-400 text-xs">{formatFileSize(file.file_size)}</span>
                            </div>
                          </div>
                          <div className="flex items-center justify-between text-xs text-dark-400">
                            <span>By {file.uploaded_by}</span>
                            <span>{new Date(file.uploaded_at).toLocaleString()}</span>
                          </div>
                        </motion.div>
                      )
                    })}
                  </AnimatePresence>
                  
                  {filteredFiles.length === 0 && (
                    <div className="text-center py-8">
                      <FileText className="w-12 h-12 text-dark-400 mx-auto mb-4" />
                      <p className="text-dark-400">No files found matching your criteria</p>
                    </div>
                  )}
                </div>
              </div>
            </div>

            {/* File Details */}
            <div>
              <AnimatePresence mode="wait">
                {selectedFile ? (
                  <motion.div
                    key={selectedFile.id}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    exit={{ opacity: 0, x: -20 }}
                    className="terminal-border rounded-lg p-6 bg-dark-100"
                  >
                    <h3 className="text-lg font-semibold text-white mb-4">File Details</h3>

                    <div className="space-y-4">
                      <div>
                        <label className="text-sm text-dark-400">Filename</label>
                        <p className="text-white break-all">{selectedFile.original_filename}</p>
                      </div>

                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="text-sm text-dark-400">Size</label>
                          <p className="text-white font-mono">{formatFileSize(selectedFile.file_size)}</p>
                        </div>
                        <div>
                          <label className="text-sm text-dark-400">Type</label>
                          <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium border ${fileTypeColors[selectedFile.file_type]}`}>
                            {selectedFile.file_type.replace('_', ' ').toUpperCase()}
                          </span>
                        </div>
                      </div>

                      <div>
                        <label className="text-sm text-dark-400">Hash (SHA256)</label>
                        <p className="text-white font-mono text-xs break-all">{selectedFile.file_hash}</p>
                      </div>

                      <div>
                        <label className="text-sm text-dark-400">Status</label>
                        <div className="flex items-center space-x-2">
                          <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium ${
                            selectedFile.status === 'clean' ? 'bg-green-400/10 text-green-400' :
                            selectedFile.status === 'infected' ? 'bg-red-400/10 text-red-400' :
                            selectedFile.status === 'quarantined' ? 'bg-orange-400/10 text-orange-400' :
                            'bg-blue-400/10 text-blue-400'
                          }`}>
                            {selectedFile.status.toUpperCase()}
                          </span>
                        </div>
                      </div>

                      <div>
                        <label className="text-sm text-dark-400">Uploaded By</label>
                        <p className="text-white">{selectedFile.uploaded_by}</p>
                      </div>

                      <div>
                        <label className="text-sm text-dark-400">Uploaded At</label>
                        <p className="text-white font-mono">{new Date(selectedFile.uploaded_at).toLocaleString()}</p>
                      </div>

                      {selectedFile.tags && selectedFile.tags.length > 0 && (
                        <div>
                          <label className="text-sm text-dark-400 block mb-2">Tags</label>
                          <div className="flex flex-wrap gap-2">
                            {selectedFile.tags.map((tag, index) => (
                              <span key={index} className="px-2 py-1 bg-dark-200 text-dark-300 text-xs rounded-full">
                                {tag}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}

                      {selectedFile.scan_result && (
                        <div>
                          <label className="text-sm text-dark-400 block mb-2">Scan Results</label>
                          <div className="bg-dark-200 rounded-lg p-3">
                            <pre className="text-xs text-dark-300 overflow-auto">
                              {JSON.stringify(selectedFile.scan_result, null, 2)}
                            </pre>
                          </div>
                        </div>
                      )}

                      {/* Action Buttons */}
                      <div className="flex space-x-2 pt-4 border-t border-dark-300">
                        {selectedFile.status !== 'quarantined' && selectedFile.status !== 'deleted' && (
                          <button
                            onClick={() => handleQuarantineFile(selectedFile.id)}
                            className="flex items-center space-x-1 px-3 py-2 bg-orange-400/10 text-orange-400 border border-orange-400/20 rounded text-sm hover:bg-orange-400/20 transition-colors"
                          >
                            <Lock className="w-4 h-4" />
                            <span>Quarantine</span>
                          </button>
                        )}
                        <button
                          onClick={() => handleDeleteFile(selectedFile.id)}
                          className="flex items-center space-x-1 px-3 py-2 bg-red-400/10 text-red-400 border border-red-400/20 rounded text-sm hover:bg-red-400/20 transition-colors"
                        >
                          <Trash2 className="w-4 h-4" />
                          <span>Delete</span>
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
                    <FileText className="w-12 h-12 text-dark-400 mx-auto mb-4" />
                    <p className="text-dark-400">Select a file to view details</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>
      </div>

      {/* Upload Modal */}
      <AnimatePresence>
        {showUpload && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4"
            onClick={() => setShowUpload(false)}
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="terminal-border rounded-lg p-6 bg-dark-100 w-full max-w-md"
              onClick={(e) => e.stopPropagation()}
            >
              <h3 className="text-xl font-semibold text-white mb-4">Upload Files</h3>
              
              <div
                className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
                  dragActive 
                    ? 'border-cyber-green bg-cyber-green/5' 
                    : 'border-dark-300 hover:border-cyber-green/50'
                }`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
              >
                <Upload className="w-12 h-12 text-dark-400 mx-auto mb-4" />
                <p className="text-white mb-2">Drop files here or click to browse</p>
                <p className="text-dark-400 text-sm">Supports all file types up to 100MB</p>
                
                <input
                  type="file"
                  multiple
                  onChange={(e) => e.target.files && handleFileUpload(e.target.files)}
                  className="hidden"
                  id="file-upload"
                />
                <label
                  htmlFor="file-upload"
                  className="inline-block mt-4 px-4 py-2 bg-cyber-green text-dark-50 rounded cursor-pointer hover:bg-cyber-green/80 transition-colors"
                >
                  Browse Files
                </label>
              </div>

              {/* Upload Progress */}
              {Object.keys(uploadProgress).length > 0 && (
                <div className="mt-4 space-y-2">
                  {Object.entries(uploadProgress).map(([fileId, progress]) => (
                    <div key={fileId} className="bg-dark-200 rounded p-2">
                      <div className="flex justify-between text-sm mb-1">
                        <span className="text-white truncate">{fileId.split('-')[0]}</span>
                        <span className="text-dark-400">{progress}%</span>
                      </div>
                      <div className="h-1 bg-dark-300 rounded overflow-hidden">
                        <div 
                          className="h-full bg-cyber-green transition-all duration-300"
                          style={{ width: `${progress}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              )}

              <div className="flex justify-end space-x-2 mt-6">
                <button
                  onClick={() => setShowUpload(false)}
                  className="px-4 py-2 text-dark-400 hover:text-white transition-colors"
                >
                  Close
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}