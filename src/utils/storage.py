"""Document storage utility for handling file uploads"""
from typing import Optional, BinaryIO
from pathlib import Path
import uuid
import os
import logging
from src.config import settings

logger = logging.getLogger(__name__)


class StorageService:
    """Service for storing and retrieving documents
    
    This is a simple file-based storage implementation.
    In production, this should be replaced with S3/Azure Blob Storage.
    
    Requirements: 12.3
    """
    
    def __init__(self, base_path: str = "storage"):
        """Initialize storage service
        
        Args:
            base_path: Base directory for file storage
        """
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        # Create subdirectories
        self.documents_path = self.base_path / "documents"
        self.documents_path.mkdir(exist_ok=True)
        
        self.receipts_path = self.base_path / "receipts"
        self.receipts_path.mkdir(exist_ok=True)
    
    def save_document(
        self,
        file_content: bytes,
        filename: str,
        ngo_id: str,
        document_type: str = "general"
    ) -> str:
        """Save a document file
        
        Args:
            file_content: File content as bytes
            filename: Original filename
            ngo_id: NGO ID
            document_type: Type of document (certificate, registration, etc.)
            
        Returns:
            URL/path to the stored document
            
        Raises:
            Exception: If file save fails
        """
        try:
            # Generate unique filename
            file_extension = Path(filename).suffix
            unique_filename = f"{ngo_id}_{document_type}_{uuid.uuid4()}{file_extension}"
            
            # Create NGO-specific directory
            ngo_dir = self.documents_path / ngo_id
            ngo_dir.mkdir(exist_ok=True)
            
            # Save file
            file_path = ngo_dir / unique_filename
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            # Return relative path (in production, return S3 URL)
            relative_path = f"documents/{ngo_id}/{unique_filename}"
            logger.info(f"Document saved: {relative_path}")
            
            return relative_path
            
        except Exception as e:
            logger.error(f"Failed to save document: {e}")
            raise
    
    def get_document(self, document_path: str) -> Optional[bytes]:
        """Retrieve a document
        
        Args:
            document_path: Path to the document
            
        Returns:
            File content as bytes or None if not found
        """
        try:
            file_path = self.base_path / document_path
            
            if not file_path.exists():
                logger.warning(f"Document not found: {document_path}")
                return None
            
            with open(file_path, "rb") as f:
                return f.read()
                
        except Exception as e:
            logger.error(f"Failed to retrieve document: {e}")
            return None
    
    def delete_document(self, document_path: str) -> bool:
        """Delete a document
        
        Args:
            document_path: Path to the document
            
        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            file_path = self.base_path / document_path
            
            if file_path.exists():
                file_path.unlink()
                logger.info(f"Document deleted: {document_path}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to delete document: {e}")
            return False
    
    def validate_file(
        self,
        filename: str,
        file_size: int,
        allowed_extensions: Optional[list] = None,
        max_size_mb: int = 10
    ) -> tuple[bool, Optional[str]]:
        """Validate file before upload
        
        Args:
            filename: Original filename
            file_size: File size in bytes
            allowed_extensions: List of allowed file extensions
            max_size_mb: Maximum file size in MB
            
        Returns:
            Tuple of (is_valid, error_message)
            
        Requirements: 12.3
        """
        if allowed_extensions is None:
            allowed_extensions = [".pdf", ".jpg", ".jpeg", ".png", ".doc", ".docx"]
        
        # Check file extension
        file_extension = Path(filename).suffix.lower()
        if file_extension not in allowed_extensions:
            return False, f"File type not allowed. Allowed types: {', '.join(allowed_extensions)}"
        
        # Check file size
        max_size_bytes = max_size_mb * 1024 * 1024
        if file_size > max_size_bytes:
            return False, f"File size exceeds maximum allowed size of {max_size_mb}MB"
        
        return True, None


# Singleton instance
storage_service = StorageService()
