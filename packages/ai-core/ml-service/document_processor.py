
"""
Document Processing Module for NexusAI
Handles text extraction from various file formats
"""

import os
from typing import Optional, Dict, Any

class DocumentProcessor:
    """Process uploaded documents and extract text"""
    
    SUPPORTED_FORMATS = {
        '.txt': 'text/plain',
        '.md': 'text/markdown',
        '.json': 'application/json',
        '.csv': 'text/csv',
        '.py': 'text/x-python',
        '.js': 'text/javascript',
        '.ts': 'text/typescript',
    }
    
    def __init__(self):
        self.available_parsers = self._check_available_parsers()
    
    def _check_available_parsers(self) -> Dict[str, bool]:
        """Check which document parsers are available"""
        parsers = {
            'pdf': False,
            'docx': False,
            'xlsx': False,
        }
        
        try:
            import PyPDF2
            parsers['pdf'] = True
        except ImportError:
            pass
        
        try:
            import docx
            parsers['docx'] = True
        except ImportError:
            pass
        
        try:
            import openpyxl
            parsers['xlsx'] = True
        except ImportError:
            pass
        
        return parsers
    
    def extract_text(self, file_path: str) -> Dict[str, Any]:
        """Extract text from document"""
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext in self.SUPPORTED_FORMATS:
            return self._extract_text_plain(file_path)
        elif ext == '.pdf' and self.available_parsers.get('pdf'):
            return self._extract_pdf(file_path)
        elif ext == '.docx' and self.available_parsers.get('docx'):
            return self._extract_docx(file_path)
        elif ext == '.xlsx' and self.available_parsers.get('xlsx'):
            return self._extract_xlsx(file_path)
        else:
            return {
                'success': False,
                'error': f'Unsupported format: {ext}',
                'available_parsers': self.available_parsers
            }
    
    def _extract_text_plain(self, file_path: str) -> Dict[str, Any]:
        """Extract text from plain text files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            return {
                'success': True,
                'text': text,
                'char_count': len(text),
                'word_count': len(text.split())
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _extract_pdf(self, file_path: str) -> Dict[str, Any]:
        """Extract text from PDF"""
        try:
            import PyPDF2
            text = ''
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() + '\n'
            return {
                'success': True,
                'text': text,
                'page_count': len(reader.pages),
                'char_count': len(text)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _extract_docx(self, file_path: str) -> Dict[str, Any]:
        """Extract text from DOCX"""
        try:
            import docx
            doc = docx.Document(file_path)
            text = '\n'.join([p.text for p in doc.paragraphs])
            return {
                'success': True,
                'text': text,
                'paragraph_count': len(doc.paragraphs),
                'char_count': len(text)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _extract_xlsx(self, file_path: str) -> Dict[str, Any]:
        """Extract text from XLSX"""
        try:
            import openpyxl
            wb = openpyxl.load_workbook(file_path, read_only=True)
            text = ''
            for sheet in wb.worksheets:
                text += f'\nSheet: {sheet.title}\n'
                for row in sheet.iter_rows(values_only=True):
                    text += '	'.join([str(cell) if cell is not None else '' for cell in row]) + '\n'
            return {
                'success': True,
                'text': text,
                'sheet_count': len(wb.worksheets),
                'char_count': len(text)
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}
