"""
Document AI Detection Module
Implements PDF and DOCX text extraction and analysis
"""

import os
import logging
from pathlib import Path
from .math_utils import safe_float, clamp01, build_universal_verdict  # Pure mathematical helpers only
from .constants import AUTHENTIC, AI_GENERATED

logger = logging.getLogger(__name__)

# Optional PDF/DOCX libraries
try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PyPDF2 = None
    PYPDF2_AVAILABLE = False
    logger.warning("PyPDF2 not available - PDF detection will be limited")

try:
    from docx import Document as DocxDocument
    DOCX_AVAILABLE = True
except ImportError:
    DocxDocument = None
    DOCX_AVAILABLE = False
    logger.warning("python-docx not available - DOCX detection will be limited")


def extract_text_from_pdf(pdf_path):
    """
    Extract text content from PDF file.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        str: Extracted text
    """
    if not PYPDF2_AVAILABLE:
        return None
    
    try:
        text_content = []
        
        with open(pdf_path, 'rb') as file:
            if PyPDF2 is None:
                return None
            pdf_reader = PyPDF2.PdfReader(file)
            
            # Limit to first 50 pages for performance
            max_pages = min(50, len(pdf_reader.pages))
            
            for page_num in range(max_pages):
                try:
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
                except Exception as e:
                    logger.warning(f"Error extracting page {page_num}: {e}")
                    continue
        
        return '\n'.join(text_content)
        
    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
        return None


def extract_text_from_docx(docx_path):
    """
    Extract text content from DOCX file.
    
    Args:
        docx_path: Path to DOCX file
        
    Returns:
        str: Extracted text
    """
    if not DOCX_AVAILABLE:
        return None
    
    try:
        if DocxDocument is None:
            return None
        doc = DocxDocument(docx_path)
        
        text_content = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text)
        
        return '\n'.join(text_content)
        
    except Exception as e:
        logger.error(f"DOCX extraction error: {e}")
        return None


def analyze_document_metadata(file_path):
    """
    Analyze document metadata for AI generation indicators.
    
    Args:
        file_path: Path to document file
        
    Returns:
        dict: Metadata analysis results
    """
    metadata = {
        "has_metadata": False,
        "revision_count": 0,
        "creation_tool": None,
        "ai_indicators": []
    }
    
    file_ext = Path(file_path).suffix.lower()
    
    try:
        if file_ext == '.pdf' and PYPDF2_AVAILABLE:
            with open(file_path, 'rb') as file:
                if PyPDF2 is None:
                    return metadata
                pdf_reader = PyPDF2.PdfReader(file)
                
                if pdf_reader.metadata:
                    metadata["has_metadata"] = True
                    
                    # Check creator/producer for AI tools
                    creator = pdf_reader.metadata.get('/Creator', '').lower()
                    producer = pdf_reader.metadata.get('/Producer', '').lower()
                    
                    ai_tools = ['chatgpt', 'claude', 'copilot', 'gemini', 'bard', 'ai']
                    
                    for tool in ai_tools:
                        if tool in creator or tool in producer:
                            metadata["ai_indicators"].append(f"AI tool detected in metadata: {tool}")
                    
                    metadata["creation_tool"] = creator or producer
        
        elif file_ext == '.docx' and DOCX_AVAILABLE:
            if DocxDocument is None:
                return metadata
            doc = DocxDocument(file_path)
            metadata["has_metadata"] = True
            
            # DOCX core properties
            core_props = doc.core_properties
            if core_props:
                revision = getattr(core_props, 'revision', None)
                if revision:
                    try:
                        metadata["revision_count"] = int(revision)
                    except:
                        pass
    
    except Exception as e:
        logger.warning(f"Metadata extraction error: {e}")
    
    return metadata


def detect_document_ai(file_path):
    """
    Main entry point for document AI detection.
    
    Args:
        file_path: Path to document file (PDF or DOCX)
        
    Returns:
        dict: Complete detection results
    """
    if not os.path.exists(file_path):
        return {
            "success": False,
            "error": "Document file not found",
            "ai_score": 0
        }
    
    file_ext = Path(file_path).suffix.lower()
    
    # Check file size (skip very large files)
    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if file_size_mb > 50:  # 50MB limit for documents
        return {
            "success": False,
            "error": "Document file too large (>50MB)",
            "ai_score": 0,
            "note": "Large document analysis not supported"
        }
    
    # Extract text based on file type
    text = None
    
    if file_ext == '.pdf':
        if not PYPDF2_AVAILABLE:
            return {
                "success": False,
                "error": "PyPDF2 not installed - cannot analyze PDF",
                "ai_score": 0,
                "note": "Install PyPDF2 to enable PDF detection"
            }
        text = extract_text_from_pdf(file_path)
    
    elif file_ext in ['.docx', '.doc']:
        if not DOCX_AVAILABLE:
            return {
                "success": False,
                "error": "python-docx not installed - cannot analyze DOCX",
                "ai_score": 0,
                "note": "Install python-docx to enable DOCX detection"
            }
        text = extract_text_from_docx(file_path)
    
    else:
        return {
            "success": False,
            "error": f"Unsupported document format: {file_ext}",
            "ai_score": 0
        }
    
    if not text or len(text.strip()) < 50:
        return {
            "success": False,
            "error": "Insufficient text extracted from document",
            "ai_score": 0,
            "note": "Document may be image-based or encrypted"
        }
    
    try:
        # Use text detection module
        from .text_detection import detect_text_ai
        
        # Analyze extracted text
        text_result = detect_text_ai(text)
        
        if not text_result.get("success"):
            return text_result
        
        # Analyze metadata
        metadata = analyze_document_metadata(file_path)
        
        # 🏷️ STEP 3: BUILD CALIBRATED VERDICT (AUTHORITATIVE FIX)
        
        # Signals for fusion (normalized 0-1, High = AI)
        # Use text metrics as primary signals
        text_metrics = text_result.get("text_metrics", {})
        sig_perplexity = clamp01(1.0 - (safe_float(text_metrics.get("perplexity", 100)) / 100.0))
        sig_burstiness = clamp01(1.0 - safe_float(text_metrics.get("burstiness", 0.5)))
        
        # Add metadata signal as a secondary check, but don't let it override alone
        sig_metadata = 0.5
        if metadata["ai_indicators"]:
            sig_metadata = 0.9
        elif metadata["revision_count"] > 10:
            sig_metadata = 0.1
            
        signals = [sig_perplexity, sig_burstiness, sig_metadata]
        
        # Calculate universal verdict
        final_result = build_universal_verdict(
            signals=signals,
            has_provenance=False, # Document provenance is weak
            is_recompressed=False
        )
        
        return {
            "success": True,
            "ai_score": final_result["confidence"] * 100.0,
            "verdict": final_result["verdict"],
            "classification": final_result["verdict"],
            "confidence": final_result["confidence"],
            "ai_mean": final_result["ai_mean"],
            "ai_variance": final_result["ai_variance"],
            "camera_proven": final_result["proven"],
            "authentic_blockers": final_result.get("authenticity_blockers", ["Document authorship/provenance unverified"]),
            "forensic_engine_version": final_result.get("forensic_engine_version"),
            "text_metrics": text_result.get("metrics"),
            "document_metadata": metadata,
            "confidence_factors": text_result.get("confidence_factors", []),
            "extracted_text_length": len(text),
            "file_type": file_ext,
            "method": "document_text_extraction_analysis",
            "forensic_verdict": final_result.get("forensic_verdict"),
            "contextual_attribution": final_result.get("contextual_attribution")
        }
        
    except Exception as e:
        logger.error(f"Document analysis error: {e}")
        return {
            "success": False,
            "error": str(e),
            "ai_score": 0
        }



