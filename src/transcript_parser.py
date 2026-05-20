"""
Transcript parser for handling multiple text formats.
"""
import os
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class TranscriptParser:
    """Parse meeting transcripts from various file formats."""
    
    SUPPORTED_FORMATS = ['.txt', '.md', '.docx', '.pdf']
    
    def __init__(self):
        """Initialize the transcript parser."""
        self.logger = logger
    
    def parse(self, file_path: str) -> str:
        """
        Parse transcript from file.
        
        Args:
            file_path: Path to the transcript file
            
        Returns:
            Parsed transcript text
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is not supported
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Transcript file not found: {file_path}")
        
        extension = path.suffix.lower()
        
        if extension not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported file format: {extension}. "
                f"Supported formats: {', '.join(self.SUPPORTED_FORMATS)}"
            )
        
        self.logger.info(f"Parsing transcript from {file_path}")
        
        if extension == '.txt':
            return self._parse_txt(path)
        elif extension == '.md':
            return self._parse_markdown(path)
        elif extension == '.docx':
            return self._parse_docx(path)
        elif extension == '.pdf':
            return self._parse_pdf(path)
        
        raise ValueError(f"Parser not implemented for {extension}")
    
    def _parse_txt(self, path: Path) -> str:
        """Parse plain text file."""
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        self.logger.debug(f"Parsed {len(content)} characters from TXT file")
        return content
    
    def _parse_markdown(self, path: Path) -> str:
        """Parse markdown file."""
        try:
            import markdown
            with open(path, 'r', encoding='utf-8') as f:
                md_content = f.read()
            # Convert markdown to plain text (remove formatting)
            html = markdown.markdown(md_content)
            # Simple HTML tag removal
            import re
            text = re.sub('<[^<]+?>', '', html)
            self.logger.debug(f"Parsed {len(text)} characters from Markdown file")
            return text
        except ImportError:
            # Fallback to plain text if markdown library not available
            self.logger.warning("Markdown library not available, parsing as plain text")
            return self._parse_txt(path)
    
    def _parse_docx(self, path: Path) -> str:
        """Parse DOCX file."""
        try:
            from docx import Document
            doc = Document(path)
            paragraphs = [para.text for para in doc.paragraphs]
            content = '\n'.join(paragraphs)
            self.logger.debug(f"Parsed {len(content)} characters from DOCX file")
            return content
        except ImportError:
            raise ImportError(
                "python-docx library is required to parse DOCX files. "
                "Install it with: pip install python-docx"
            )
    
    def _parse_pdf(self, path: Path) -> str:
        """Parse PDF file."""
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(path)
            text_parts = []
            for page in reader.pages:
                text_parts.append(page.extract_text())
            content = '\n'.join(text_parts)
            self.logger.debug(f"Parsed {len(content)} characters from PDF file")
            return content
        except ImportError:
            raise ImportError(
                "PyPDF2 library is required to parse PDF files. "
                "Install it with: pip install PyPDF2"
            )
    
    def validate_transcript(self, text: str, min_length: int = 100) -> bool:
        """
        Validate transcript content.
        
        Args:
            text: Transcript text to validate
            min_length: Minimum required length
            
        Returns:
            True if valid, False otherwise
        """
        if not text or len(text.strip()) < min_length:
            self.logger.warning(
                f"Transcript too short: {len(text)} characters "
                f"(minimum: {min_length})"
            )
            return False
        return True

# Made with Bob
