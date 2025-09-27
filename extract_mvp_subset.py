#!/usr/bin/env python3
"""
Script per estrarre un subset rappresentativo del TMX per l'MVP
"""
import xml.etree.ElementTree as ET
import random
import json

def extract_mvp_subset(file_path, target_size=200):
    """Estrae un subset rappresentativo per l'MVP"""
    
    print(f"🎯 Estraendo subset di {target_size} segmenti per MVP...")
    
    segments = []
    
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        body = root.find('body')
        
        if body is not None:
            for i, tu in enumerate(body.findall('tu')):
                # Estrai segmenti EN e IT
                en_seg = ""
                it_seg = ""
                creation_date = tu.get('creationdate', '')
                
                for tuv in tu.findall('tuv'):
                    lang = tuv.get('{http://www.w3.org/XML/1998/namespace}lang')
                    seg = tuv.find('seg')
                    
                    if seg is not None and seg.text:
                        if lang == 'en':
                            en_seg = seg.text.strip()
                        elif lang == 'it':
                            it_seg = seg.text.strip()
                
                if en_seg and it_seg:  # Solo segmenti completi
                    segments.append({
                        'id': i + 1,
                        'en': en_seg,
                        'it': it_seg,
                        'en_words': len(en_seg.split()),
                        'it_words': len(it_seg.split()),
                        'creation_date': creation_date
                    })
    
    except ET.ParseError as e:
        print(f"❌ Errore parsing XML: {e}")
        return None
    
    print(f"📊 Totale segmenti validi: {len(segments)}")
    
    # Strategia di sampling stratificato per rappresentatività
    selected = []
    
    # 1. Segmenti corti (1-5 parole) - 25%
    short_segments = [s for s in segments if s['en_words'] <= 5]
    selected.extend(random.sample(short_segments, min(target_size//4, len(short_segments))))
    
    # 2. Segmenti medi (6-20 parole) - 50%
    medium_segments = [s for s in segments if 6 <= s['en_words'] <= 20]
    selected.extend(random.sample(medium_segments, min(target_size//2, len(medium_segments))))
    
    # 3. Segmenti lunghi (21-50 parole) - 20%
    long_segments = [s for s in segments if 21 <= s['en_words'] <= 50]
    selected.extend(random.sample(long_segments, min(target_size//5, len(long_segments))))
    
    # 4. Segmenti molto lunghi (50+ parole) - 5%
    very_long_segments = [s for s in segments if s['en_words'] > 50]
    selected.extend(random.sample(very_long_segments, min(target_size//20, len(very_long_segments))))
    
    # Completare fino a target_size se necessario
    remaining_needed = target_size - len(selected)
    if remaining_needed > 0:
        remaining_segments = [s for s in segments if s not in selected]
        selected.extend(random.sample(remaining_segments, min(remaining_needed, len(remaining_segments))))
    
    # Ordina per ID originale
    selected.sort(key=lambda x: x['id'])
    
    print(f"✅ Subset estratto: {len(selected)} segmenti")
    
    # Statistiche del subset
    lengths = [s['en_words'] for s in selected]
    print(f"📏 Lunghezze nel subset:")
    print(f"   • Corti (1-5): {len([l for l in lengths if l <= 5])}")
    print(f"   • Medi (6-20): {len([l for l in lengths if 6 <= l <= 20])}")
    print(f"   • Lunghi (21-50): {len([l for l in lengths if 21 <= l <= 50])}")
    print(f"   • Molto lunghi (50+): {len([l for l in lengths if l > 50])}")
    
    return selected

def save_as_json(segments, output_file):
    """Salva i segmenti in formato JSON"""
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            'metadata': {
                'total_segments': len(segments),
                'source': 'DELILLO_collection-2025-09-27-export.tmx',
                'extraction_date': '2025-09-27',
                'description': 'MVP subset for translation memory explorer'
            },
            'segments': segments
        }, f, ensure_ascii=False, indent=2)
    
    print(f"💾 Subset salvato in: {output_file}")

def create_mini_tmx(segments, output_file):
    """Crea un mini file TMX con i segmenti selezionati"""
    
    tmx_content = '''<?xml version="1.0" encoding="utf-8"?>
<tmx version="1.4">
<header creationtool="TMX-MVP-Extractor" creationtoolversion="1.0.0" segtype="sentence" o-tmf="ATM" adminlang="en-US" srclang="en" datatype="plaintext">
</header>
<body>
'''
    
    for seg in segments:
        tmx_content += f'''
<tu creationdate="{seg['creation_date']}">
<tuv xml:lang="en">
<seg>{seg['en']}</seg>
</tuv>
<tuv xml:lang="it">
<seg>{seg['it']}</seg>
</tuv>
</tu>'''
    
    tmx_content += '''
</body>
</tmx>'''
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(tmx_content)
    
    print(f"💾 Mini TMX salvato in: {output_file}")

if __name__ == "__main__":
    # Imposta seed per riproducibilità
    random.seed(42)
    
    # Estrai subset
    subset = extract_mvp_subset("DELILLO_collection-2025-09-27-export.tmx", 200)
    
    if subset:
        # Salva in vari formati
        save_as_json(subset, "mvp_subset.json")
        create_mini_tmx(subset, "mvp_subset.tmx")
        
        print("\n🎉 Subset MVP creato con successo!")
        print("📁 File generati:")
        print("   • mvp_subset.json (formato JSON per sviluppo)")
        print("   • mvp_subset.tmx (formato TMX compatibile)")