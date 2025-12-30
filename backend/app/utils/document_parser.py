import os
from typing import List, Dict, Any
import PyPDF2
import docx
import markdown
from bs4 import BeautifulSoup
import yaml
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class DocumentParser:
    """Parse various document formats for investor materials"""
    
    @staticmethod
    def parse_file(file_path: str, project: str, module_type: str) -> List[Dict[str, Any]]:
        """Parse a single file and return structured content"""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Determine parser based on file extension
        extension = path.suffix.lower()
        
        try:
            if extension == '.pdf':
                content = DocumentParser._parse_pdf(path)
            elif extension in ['.docx', '.doc']:
                content = DocumentParser._parse_docx(path)
            elif extension == '.md':
                content = DocumentParser._parse_markdown(path)
            elif extension in ['.yaml', '.yml']:
                content = DocumentParser._parse_yaml(path)
            elif extension == '.json':
                content = DocumentParser._parse_json(path)
            elif extension in ['.txt', '.csv', '.tsv']:
                content = DocumentParser._parse_text(path)
            else:
                logger.warning(f"Unsupported file type: {extension}")
                content = [{"text": f"Unsupported file type: {extension}", "metadata": {}}]
            
            # Add project metadata
            for chunk in content:
                chunk["metadata"]["project"] = project
                chunk["metadata"]["source"] = str(path.relative_to(Path.cwd()))
                chunk["metadata"]["module_type"] = module_type
                chunk["metadata"]["file_type"] = extension.lstrip('.')
            
            return content
            
        except Exception as e:
            logger.error(f"Error parsing {file_path}: {str(e)}")
            raise
    
    @staticmethod
    def _parse_pdf(path: Path) -> List[Dict[str, Any]]:
        """Parse PDF files"""
        content = []
        
        with open(path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                text = page.extract_text()
                if text.strip():
                    content.append({
                        "text": text,
                        "metadata": {
                            "page": page_num,
                            "total_pages": len(pdf_reader.pages)
                        }
                    })
        
        return content
    
    @staticmethod
    def _parse_docx(path: Path) -> List[Dict[str, Any]]:
        """Parse DOCX files"""
        doc = docx.Document(path)
        content = []
        
        for para in doc.paragraphs:
            if para.text.strip():
                content.append({
                    "text": para.text,
                    "metadata": {
                        "style": para.style.name if para.style else None
                    }
                })
        
        return content
    
    @staticmethod
    def _parse_markdown(path: Path) -> List[Dict[str, Any]]:
        """Parse Markdown files"""
        with open(path, 'r', encoding='utf-8') as file:
            md_content = file.read()
        
        # Parse markdown sections
        lines = md_content.split('\n')
        sections = []
        current_section = []
        current_heading = ""
        
        for line in lines:
            if line.startswith('# '):
                if current_section:
                    sections.append({
                        "heading": current_heading,
                        "content": '\n'.join(current_section)
                    })
                current_heading = line[2:].strip()
                current_section = []
            else:
                current_section.append(line)
        
        if current_section:
            sections.append({
                "heading": current_heading,
                "content": '\n'.join(current_section)
            })
        
        return [{"text": f"{s['heading']}\n{s['content']}", "metadata": {}} for s in sections]
    
    @staticmethod
    def _parse_yaml(path: Path) -> List[Dict[str, Any]]:
        """Parse YAML files"""
        with open(path, 'r') as file:
            data = yaml.safe_load(file)
        
        # Convert YAML to readable text
        if isinstance(data, dict):
            text = yaml.dump(data, default_flow_style=False)
        else:
            text = str(data)
        
        return [{"text": text, "metadata": {"format": "yaml"}}]
    
    @staticmethod
    def _parse_json(path: Path) -> List[Dict[str, Any]]:
        """Parse JSON files"""
        with open(path, 'r') as file:
            data = json.load(file)
        
        # Convert JSON to readable text
        text = json.dumps(data, indent=2)
        
        return [{"text": text, "metadata": {"format": "json"}}]
    
    @staticmethod
    def _parse_text(path: Path) -> List[Dict[str, Any]]:
        """Parse plain text files"""
        with open(path, 'r', encoding='utf-8') as file:
            text = file.read()
        
        return [{"text": text, "metadata": {}}]

