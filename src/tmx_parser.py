#!/usr/bin/env python3
"""
TMX Parser - Handle TMX file parsing and data extraction
"""
import xml.etree.ElementTree as ET
import json
from typing import List, Dict, Optional

class TMXParser:
    """Parser for TMX (Translation Memory eXchange) files"""
    
    def __init__(self):
        self.segments = []
        self.metadata = {}
    
    def parse_tmx_file(self, file_path: str) -> Dict:
        """
        Parse a TMX file and return structured data
        
        Args:
            file_path: Path to the TMX file
            
        Returns:
            Dictionary with metadata and segments
        """
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Extract header information
            header = root.find('header')
            if header is not None:
                self.metadata = {
                    'creation_tool': header.get('creationtool', 'Unknown'),
                    'version': header.get('creationtoolversion', 'Unknown'),
                    'source_lang': header.get('srclang', 'Unknown'),
                    'admin_lang': header.get('adminlang', 'Unknown'),
                    'data_type': header.get('datatype', 'Unknown')
                }
            
            # Extract translation units
            body = root.find('body')
            segments = []
            
            if body is not None:
                for i, tu in enumerate(body.findall('tu')):
                    segment = self._parse_translation_unit(tu, i + 1)
                    if segment:
                        segments.append(segment)
            
            self.segments = segments
            
            return {
                'metadata': self.metadata,
                'segments': segments,
                'total_segments': len(segments)
            }
            
        except ET.ParseError as e:
            raise Exception(f"XML parsing error: {e}")
        except Exception as e:
            raise Exception(f"Error parsing TMX file: {e}")
    
    def _parse_translation_unit(self, tu_element, segment_id: int) -> Optional[Dict]:
        """
        Parse a single translation unit (TU)
        
        Args:
            tu_element: XML element for the TU
            segment_id: Unique ID for the segment
            
        Returns:
            Dictionary with segment data or None if invalid
        """
        creation_date = tu_element.get('creationdate', '')
        
        # Extract source and target segments
        en_seg, it_seg = "", ""
        
        for tuv in tu_element.findall('tuv'):
            lang = tuv.get('{http://www.w3.org/XML/1998/namespace}lang')
            seg_element = tuv.find('seg')
            
            if seg_element is not None and seg_element.text:
                if lang == 'en':
                    en_seg = seg_element.text.strip()
                elif lang == 'it':
                    it_seg = seg_element.text.strip()
        
        # Only return complete translation pairs
        if en_seg and it_seg:
            return {
                'id': segment_id,
                'en': en_seg,
                'it': it_seg,
                'en_words': len(en_seg.split()),
                'it_words': len(it_seg.split()),
                'creation_date': creation_date,
                'char_count_en': len(en_seg),
                'char_count_it': len(it_seg)
            }
        
        return None
    
    def parse_json_data(self, json_path: str) -> Dict:
        """
        Load segments from JSON file (faster than parsing TMX)
        
        Args:
            json_path: Path to JSON file
            
        Returns:
            Dictionary with segments data
        """
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.segments = data.get('segments', [])
                self.metadata = data.get('metadata', {})
                return data
        except Exception as e:
            raise Exception(f"Error loading JSON data: {e}")
    
    def get_segments(self) -> List[Dict]:
        """Get all parsed segments"""
        return self.segments
    
    def get_metadata(self) -> Dict:
        """Get file metadata"""
        return self.metadata
    
    def search_segments(self, query: str, limit: int = 100) -> List[Dict]:
        """
        Search segments by text content
        
        Args:
            query: Search query
            limit: Maximum results to return
            
        Returns:
            List of matching segments
        """
        if not query:
            return []
        
        query_lower = query.lower()
        results = []
        
        for segment in self.segments:
            if (query_lower in segment['en'].lower() or 
                query_lower in segment['it'].lower()):
                results.append(segment)
                if len(results) >= limit:
                    break
        
        return results