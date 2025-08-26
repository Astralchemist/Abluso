from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, BackgroundTasks
from fastapi.responses import FileResponse, StreamingResponse
from typing import List, Optional, Dict, Any
from datetime import datetime
import os
import uuid
import shutil
import mimetypes
import hashlib
from pathlib import Path
import zipfile
import io

from app.core.auth import verify_access_token
from app.core.database import get_supabase
from app.core.config import get_settings
from app.schemas.files import (
    FileUploadResponse, FileMetadata, FileListResponse,
    DownloadRequest, BulkDownloadRequest
)
from app.services.file_service import FileStorageService, FileValidationService
from app.services.background_tasks import celery_app

router = APIRouter(prefix="/files", tags=["file_management"])
settings = get_settings()

# Initialize file services
file_storage = FileStorageService()
file_validator = FileValidationService()

# Allowed file types for different purposes
ALLOWED_SAMPLE_TYPES = {
    ".exe", ".dll", ".bin", ".raw", ".dump", ".pcap", ".log", ".txt", ".json", ".xml"
}
ALLOWED_CONFIG_TYPES = {
    ".json", ".yaml", ".yml", ".xml", ".conf", ".cfg", ".ini", ".txt"
}
ALLOWED_REPORT_TYPES = {
    ".pdf", ".html", ".txt", ".json", ".csv", ".xlsx"
}

MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
MAX_BULK_FILES = 50


@router.post("/upload/threat-sample", response_model=FileUploadResponse)
async def upload_threat_sample(
    file: UploadFile = File(...),
    description: Optional[str] = None,
    tags: Optional[str] = None,
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Upload threat sample file for analysis"""
    try:
        # Validate file
        await _validate_upload(file, ALLOWED_SAMPLE_TYPES, "threat_sample")
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = Path(file.filename).suffix.lower()
        safe_filename = f"{file_id}{file_extension}"
        
        # Calculate file hash
        file_content = await file.read()
        file_hash = hashlib.sha256(file_content).hexdigest()
        
        # Check for duplicate files
        existing_file = supabase.table("file_metadata").select("*").eq("file_hash", file_hash).execute()
        if existing_file.data:
            return FileUploadResponse(
                file_id=existing_file.data[0]["id"],
                filename=existing_file.data[0]["original_filename"],
                status="duplicate",
                message="File already exists in the system"
            )
        
        # Save file to storage
        file_path = await file_storage.save_file(
            file_content, safe_filename, "threat_samples"
        )
        
        # Parse tags
        tag_list = [tag.strip() for tag in tags.split(",")] if tags else []
        
        # Store file metadata
        metadata = {
            "id": file_id,
            "original_filename": file.filename,
            "stored_filename": safe_filename,
            "file_path": str(file_path),
            "file_size": len(file_content),
            "file_hash": file_hash,
            "mime_type": file.content_type or mimetypes.guess_type(file.filename)[0],
            "file_type": "threat_sample",
            "description": description,
            "tags": tag_list,
            "uploaded_by": current_user,
            "uploaded_at": datetime.utcnow().isoformat(),
            "status": "uploaded"
        }
        
        result = supabase.table("file_metadata").insert(metadata).execute()
        
        if not result.data:
            # Cleanup file if database insert failed
            await file_storage.delete_file(file_path)
            raise HTTPException(status_code=500, detail="Failed to store file metadata")
        
        # Queue virus scan
        celery_app.send_task(
            'app.services.background_tasks.scan_uploaded_file',
            args=[file_id, str(file_path)]
        )
        
        return FileUploadResponse(
            file_id=file_id,
            filename=file.filename,
            status="uploaded",
            message="File uploaded successfully and queued for scanning"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/upload/config", response_model=FileUploadResponse)
async def upload_config_file(
    file: UploadFile = File(...),
    config_type: str = Query(..., description="Type of configuration (engine_config, system_config, etc.)"),
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Upload configuration file"""
    try:
        # Validate file
        await _validate_upload(file, ALLOWED_CONFIG_TYPES, "config")
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = Path(file.filename).suffix.lower()
        safe_filename = f"{config_type}_{file_id}{file_extension}"
        
        # Read and validate config content
        file_content = await file.read()
        await file_validator.validate_config_file(file_content, file_extension)
        
        # Save file to storage
        file_path = await file_storage.save_file(
            file_content, safe_filename, "configs"
        )
        
        # Store file metadata
        metadata = {
            "id": file_id,
            "original_filename": file.filename,
            "stored_filename": safe_filename,
            "file_path": str(file_path),
            "file_size": len(file_content),
            "file_hash": hashlib.sha256(file_content).hexdigest(),
            "mime_type": file.content_type or mimetypes.guess_type(file.filename)[0],
            "file_type": "config",
            "config_type": config_type,
            "uploaded_by": current_user,
            "uploaded_at": datetime.utcnow().isoformat(),
            "status": "uploaded"
        }
        
        result = supabase.table("file_metadata").insert(metadata).execute()
        
        if not result.data:
            await file_storage.delete_file(file_path)
            raise HTTPException(status_code=500, detail="Failed to store file metadata")
        
        return FileUploadResponse(
            file_id=file_id,
            filename=file.filename,
            status="uploaded",
            message="Configuration file uploaded successfully"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Config upload failed: {str(e)}")


@router.post("/upload/bulk", response_model=List[FileUploadResponse])
async def upload_bulk_files(
    files: List[UploadFile] = File(...),
    file_type: str = Query("threat_sample", description="Type of files being uploaded"),
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Upload multiple files in bulk"""
    try:
        if len(files) > MAX_BULK_FILES:
            raise HTTPException(
                status_code=400, 
                detail=f"Too many files. Maximum {MAX_BULK_FILES} files allowed"
            )
        
        # Determine allowed types based on file_type
        if file_type == "threat_sample":
            allowed_types = ALLOWED_SAMPLE_TYPES
        elif file_type == "config":
            allowed_types = ALLOWED_CONFIG_TYPES
        else:
            raise HTTPException(status_code=400, detail="Invalid file type")
        
        results = []
        
        for file in files:
            try:
                # Validate each file
                await _validate_upload(file, allowed_types, file_type)
                
                # Generate unique filename
                file_id = str(uuid.uuid4())
                file_extension = Path(file.filename).suffix.lower()
                safe_filename = f"{file_id}{file_extension}"
                
                # Read file content
                file_content = await file.read()
                file_hash = hashlib.sha256(file_content).hexdigest()
                
                # Save file to storage
                file_path = await file_storage.save_file(
                    file_content, safe_filename, f"{file_type}s"
                )
                
                # Store file metadata
                metadata = {
                    "id": file_id,
                    "original_filename": file.filename,
                    "stored_filename": safe_filename,
                    "file_path": str(file_path),
                    "file_size": len(file_content),
                    "file_hash": file_hash,
                    "mime_type": file.content_type or mimetypes.guess_type(file.filename)[0],
                    "file_type": file_type,
                    "uploaded_by": current_user,
                    "uploaded_at": datetime.utcnow().isoformat(),
                    "status": "uploaded"
                }
                
                result = supabase.table("file_metadata").insert(metadata).execute()
                
                if result.data:
                    results.append(FileUploadResponse(
                        file_id=file_id,
                        filename=file.filename,
                        status="uploaded",
                        message="File uploaded successfully"
                    ))
                else:
                    await file_storage.delete_file(file_path)
                    results.append(FileUploadResponse(
                        file_id="",
                        filename=file.filename,
                        status="failed",
                        message="Failed to store file metadata"
                    ))
                    
            except Exception as e:
                results.append(FileUploadResponse(
                    file_id="",
                    filename=file.filename,
                    status="failed",
                    message=str(e)
                ))
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk upload failed: {str(e)}")


@router.get("/list", response_model=FileListResponse)
async def list_files(
    file_type: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    search: Optional[str] = Query(None),
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """List user's uploaded files with filtering and pagination"""
    try:
        query = supabase.table("file_metadata").select("*").eq("uploaded_by", current_user)
        
        if file_type:
            query = query.eq("file_type", file_type)
        
        if search:
            query = query.or_(f"original_filename.ilike.%{search}%,description.ilike.%{search}%")
        
        # Get total count
        total_count = query.execute().count or 0
        
        # Apply pagination
        offset = (page - 1) * limit
        result = query.order("uploaded_at", desc=True).range(offset, offset + limit - 1).execute()
        
        files = [FileMetadata(**file_data) for file_data in result.data]
        
        return FileListResponse(
            files=files,
            total=total_count,
            page=page,
            limit=limit,
            total_pages=(total_count + limit - 1) // limit
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list files: {str(e)}")


@router.get("/download/{file_id}")
async def download_file(
    file_id: str,
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Download a specific file"""
    try:
        # Get file metadata
        file_result = supabase.table("file_metadata").select("*").eq("id", file_id).execute()
        
        if not file_result.data:
            raise HTTPException(status_code=404, detail="File not found")
        
        file_data = file_result.data[0]
        
        # Check if user owns the file or is admin
        if file_data["uploaded_by"] != current_user:
            user_result = supabase.table("users").select("role").eq("id", current_user).execute()
            if not user_result.data or user_result.data[0]["role"] != "admin":
                raise HTTPException(status_code=403, detail="Access denied")
        
        # Check if file exists
        file_path = Path(file_data["file_path"])
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found on storage")
        
        # Log download activity
        supabase.table("file_activity").insert({
            "file_id": file_id,
            "user_id": current_user,
            "action": "download",
            "timestamp": datetime.utcnow().isoformat()
        }).execute()
        
        # Return file
        return FileResponse(
            path=str(file_path),
            filename=file_data["original_filename"],
            media_type=file_data["mime_type"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Download failed: {str(e)}")


@router.post("/download/bulk")
async def download_bulk_files(
    request: BulkDownloadRequest,
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Download multiple files as a ZIP archive"""
    try:
        if len(request.file_ids) > MAX_BULK_FILES:
            raise HTTPException(
                status_code=400, 
                detail=f"Too many files. Maximum {MAX_BULK_FILES} files allowed"
            )
        
        # Get file metadata for all requested files
        files_result = supabase.table("file_metadata").select("*").in_("id", request.file_ids).execute()
        
        if not files_result.data:
            raise HTTPException(status_code=404, detail="No files found")
        
        # Check access permissions
        for file_data in files_result.data:
            if file_data["uploaded_by"] != current_user:
                user_result = supabase.table("users").select("role").eq("id", current_user).execute()
                if not user_result.data or user_result.data[0]["role"] != "admin":
                    raise HTTPException(status_code=403, detail=f"Access denied to file: {file_data['original_filename']}")
        
        # Create ZIP file in memory
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for file_data in files_result.data:
                file_path = Path(file_data["file_path"])
                if file_path.exists():
                    zip_file.write(file_path, file_data["original_filename"])
                    
                    # Log download activity
                    supabase.table("file_activity").insert({
                        "file_id": file_data["id"],
                        "user_id": current_user,
                        "action": "bulk_download",
                        "timestamp": datetime.utcnow().isoformat()
                    }).execute()
        
        zip_buffer.seek(0)
        
        # Generate ZIP filename
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"abluso_files_{timestamp}.zip"
        
        return StreamingResponse(
            io.BytesIO(zip_buffer.read()),
            media_type="application/zip",
            headers={"Content-Disposition": f"attachment; filename={zip_filename}"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Bulk download failed: {str(e)}")


@router.delete("/delete/{file_id}")
async def delete_file(
    file_id: str,
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Delete a file"""
    try:
        # Get file metadata
        file_result = supabase.table("file_metadata").select("*").eq("id", file_id).execute()
        
        if not file_result.data:
            raise HTTPException(status_code=404, detail="File not found")
        
        file_data = file_result.data[0]
        
        # Check if user owns the file or is admin
        if file_data["uploaded_by"] != current_user:
            user_result = supabase.table("users").select("role").eq("id", current_user).execute()
            if not user_result.data or user_result.data[0]["role"] != "admin":
                raise HTTPException(status_code=403, detail="Access denied")
        
        # Delete file from storage
        file_path = Path(file_data["file_path"])
        if file_path.exists():
            await file_storage.delete_file(file_path)
        
        # Mark file as deleted in database (soft delete)
        supabase.table("file_metadata").update({
            "status": "deleted",
            "deleted_at": datetime.utcnow().isoformat(),
            "deleted_by": current_user
        }).eq("id", file_id).execute()
        
        # Log deletion activity
        supabase.table("file_activity").insert({
            "file_id": file_id,
            "user_id": current_user,
            "action": "delete",
            "timestamp": datetime.utcnow().isoformat()
        }).execute()
        
        return {"status": "deleted", "file_id": file_id}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")


@router.get("/stats")
async def get_file_stats(
    current_user: str = Depends(verify_access_token),
    supabase = Depends(get_supabase)
):
    """Get file upload statistics for the user"""
    try:
        # Get user's file statistics
        stats_query = supabase.table("file_metadata").select("file_type, file_size, status", count="exact").eq("uploaded_by", current_user)
        
        total_files = stats_query.execute().count or 0
        
        # Get breakdown by file type
        type_stats = {}
        for file_type in ["threat_sample", "config", "report"]:
            type_result = supabase.table("file_metadata").select("*", count="exact").eq("uploaded_by", current_user).eq("file_type", file_type).execute()
            type_stats[file_type] = type_result.count or 0
        
        # Calculate total storage used
        size_result = supabase.table("file_metadata").select("file_size").eq("uploaded_by", current_user).neq("status", "deleted").execute()
        total_size = sum(file_data.get("file_size", 0) for file_data in size_result.data)
        
        return {
            "total_files": total_files,
            "files_by_type": type_stats,
            "total_storage_bytes": total_size,
            "total_storage_mb": round(total_size / (1024 * 1024), 2)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")


# Helper functions
async def _validate_upload(file: UploadFile, allowed_types: set, file_category: str):
    """Validate uploaded file"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    # Check file extension
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in allowed_types:
        raise HTTPException(
            status_code=400, 
            detail=f"File type not allowed for {file_category}. Allowed types: {', '.join(allowed_types)}"
        )
    
    # Check file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400, 
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024 * 1024)}MB"
        )
    
    if file_size == 0:
        raise HTTPException(status_code=400, detail="Empty file not allowed")