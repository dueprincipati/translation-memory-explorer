#!/usr/bin/env python3
"""
Translation Memory Explorer - Main Flask Application
"""
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
import os
import json
from src.tmx_parser import TMXParser
from src.stats import StatsCalculator

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
CORS(app)

# Global variables for data
segments_data = None
parser = TMXParser()
stats_calculator = StatsCalculator()

def load_data():
    """Load the MVP dataset"""
    global segments_data
    try:
        with open('mvp_subset.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            segments_data = data['segments']
            print(f"✅ Loaded {len(segments_data)} segments")
            return True
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return False

@app.route('/')
def index():
    """Homepage"""
    if segments_data is None:
        load_data()
    
    total_segments = len(segments_data) if segments_data else 0
    
    return render_template('index.html', 
                         total_segments=total_segments)

@app.route('/explorer')
def explorer():
    """Main explorer interface"""
    if segments_data is None:
        load_data()
    
    # Pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = int(os.getenv('MAX_SEGMENTS_PER_PAGE', 20))
    search_query = request.args.get('q', '', type=str)
    
    # Filter segments based on search
    filtered_segments = segments_data
    if search_query:
        filtered_segments = [
            seg for seg in segments_data 
            if search_query.lower() in seg['en'].lower() 
            or search_query.lower() in seg['it'].lower()
        ]
    
    # Pagination
    total = len(filtered_segments)
    start = (page - 1) * per_page
    end = start + per_page
    segments_page = filtered_segments[start:end]
    
    # Pagination info
    pagination = {
        'page': page,
        'per_page': per_page,
        'total': total,
        'pages': (total + per_page - 1) // per_page,
        'has_prev': page > 1,
        'has_next': page * per_page < total,
        'prev_num': page - 1 if page > 1 else None,
        'next_num': page + 1 if page * per_page < total else None
    }
    
    return render_template('explorer.html',
                         segments=segments_page,
                         pagination=pagination,
                         search_query=search_query,
                         total_found=total)

@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics"""
    if segments_data is None:
        load_data()
    
    if not segments_data:
        return jsonify({'error': 'No data loaded'}), 500
    
    stats = stats_calculator.calculate_basic_stats(segments_data)
    return jsonify(stats)

@app.route('/api/search')
def api_search():
    """API endpoint for search"""
    if segments_data is None:
        load_data()
    
    query = request.args.get('q', '', type=str)
    limit = request.args.get('limit', 10, type=int)
    
    if not query:
        return jsonify({'results': []})
    
    # Simple text search
    results = []
    for seg in segments_data:
        if (query.lower() in seg['en'].lower() or 
            query.lower() in seg['it'].lower()):
            results.append(seg)
            if len(results) >= limit:
                break
    
    return jsonify({
        'query': query,
        'total_found': len(results),
        'results': results
    })

@app.route('/api/segment/<int:segment_id>')
def api_segment(segment_id):
    """API endpoint for single segment"""
    if segments_data is None:
        load_data()
    
    segment = next((seg for seg in segments_data if seg['id'] == segment_id), None)
    
    if not segment:
        return jsonify({'error': 'Segment not found'}), 404
    
    return jsonify(segment)

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    print("🚀 Starting Translation Memory Explorer...")
    
    # Load data on startup
    if load_data():
        print("📊 Data loaded successfully")
    else:
        print("⚠️  Warning: Could not load data")
    
    # Run the app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    )