#!/usr/bin/env python3
"""
Script per analizzare la struttura del file TMX DeLillo
"""
import xml.etree.ElementTree as ET
import re
from collections import defaultdict, Counter
import statistics

def analyze_tmx(file_path):
    """Analizza il file TMX e restituisce statistiche dettagliate"""
    
    print("🔍 Analizzando file TMX...")
    
    # Contatori e statistiche
    tu_count = 0
    segment_lengths = {'en': [], 'it': []}
    empty_segments = {'en': 0, 'it': 0}
    identical_translations = 0
    problematic_segments = []
    
    try:
        # Parse del file XML
        tree = ET.parse(file_path)
        root = tree.getroot()
        
        # Informazioni header
        header = root.find('header')
        if header is not None:
            print(f"📋 Tool di creazione: {header.get('creationtool', 'N/A')}")
            print(f"📋 Versione: {header.get('creationtoolversion', 'N/A')}")
            print(f"📋 Lingua source: {header.get('srclang', 'N/A')}")
        
        # Analisi TU
        body = root.find('body')
        if body is not None:
            for tu in body.findall('tu'):
                tu_count += 1
                
                # Estrai segmenti EN e IT
                en_seg = ""
                it_seg = ""
                
                for tuv in tu.findall('tuv'):
                    lang = tuv.get('{http://www.w3.org/XML/1998/namespace}lang')
                    seg = tuv.find('seg')
                    
                    if seg is not None and seg.text:
                        if lang == 'en':
                            en_seg = seg.text.strip()
                        elif lang == 'it':
                            it_seg = seg.text.strip()
                
                # Statistiche
                if en_seg:
                    segment_lengths['en'].append(len(en_seg.split()))
                else:
                    empty_segments['en'] += 1
                    
                if it_seg:
                    segment_lengths['it'].append(len(it_seg.split()))
                else:
                    empty_segments['it'] += 1
                
                # Traduzioni identiche
                if en_seg == it_seg and en_seg:
                    identical_translations += 1
                
                # Segmenti problematici
                if len(en_seg) > 500 or len(it_seg) > 500:
                    problematic_segments.append({
                        'en': en_seg[:100] + "..." if len(en_seg) > 100 else en_seg,
                        'it': it_seg[:100] + "..." if len(it_seg) > 100 else it_seg,
                        'tu_num': tu_count
                    })
    
    except ET.ParseError as e:
        print(f"❌ Errore parsing XML: {e}")
        return None
    
    # Statistiche finali
    print(f"\n📊 STATISTICHE GENERALI")
    print(f"• Totale unità di traduzione: {tu_count:,}")
    print(f"• Segmenti vuoti EN: {empty_segments['en']}")
    print(f"• Segmenti vuoti IT: {empty_segments['it']}")
    print(f"• Traduzioni identiche: {identical_translations}")
    
    if segment_lengths['en']:
        print(f"\n📏 LUNGHEZZE SEGMENTI (parole)")
        print(f"EN - Media: {statistics.mean(segment_lengths['en']):.1f}")
        print(f"EN - Mediana: {statistics.median(segment_lengths['en']):.1f}")
        print(f"EN - Min: {min(segment_lengths['en'])}, Max: {max(segment_lengths['en'])}")
        
        print(f"IT - Media: {statistics.mean(segment_lengths['it']):.1f}")
        print(f"IT - Mediana: {statistics.median(segment_lengths['it']):.1f}")
        print(f"IT - Min: {min(segment_lengths['it'])}, Max: {max(segment_lengths['it'])}")
    
    # Distribuzione lunghezze
    print(f"\n📈 DISTRIBUZIONE LUNGHEZZE (EN)")
    length_distribution = Counter()
    for length in segment_lengths['en']:
        if length <= 5:
            length_distribution['1-5 parole'] += 1
        elif length <= 15:
            length_distribution['6-15 parole'] += 1
        elif length <= 30:
            length_distribution['16-30 parole'] += 1
        elif length <= 50:
            length_distribution['31-50 parole'] += 1
        else:
            length_distribution['50+ parole'] += 1
    
    for category, count in length_distribution.most_common():
        percentage = (count / len(segment_lengths['en'])) * 100
        print(f"• {category}: {count:,} ({percentage:.1f}%)")
    
    if problematic_segments:
        print(f"\n⚠️  SEGMENTI MOLTO LUNGHI (primi 5):")
        for i, seg in enumerate(problematic_segments[:5]):
            print(f"{i+1}. TU#{seg['tu_num']}")
            print(f"   EN: {seg['en']}")
            print(f"   IT: {seg['it']}\n")
    
    return {
        'total_tus': tu_count,
        'segment_lengths': segment_lengths,
        'empty_segments': empty_segments,
        'identical_translations': identical_translations,
        'problematic_segments': problematic_segments
    }

if __name__ == "__main__":
    analyze_tmx("DELILLO_collection-2025-09-27-export.tmx")