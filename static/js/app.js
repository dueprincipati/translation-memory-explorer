// Translation Memory Explorer - JavaScript
console.log('🚀 Translation Memory Explorer loaded');

// Global app object
const TMExplorer = {
    init() {
        console.log('Initializing Translation Memory Explorer...');
        this.setupEventListeners();
        this.setupKeyboardShortcuts();
    },

    setupEventListeners() {
        // Search form enhancements
        const searchInput = document.getElementById('searchInput');
        if (searchInput) {
            // Auto-submit on Enter
            searchInput.addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    e.target.closest('form').submit();
                }
            });

            // Clear button functionality
            const clearBtn = document.querySelector('.search-clear');
            if (clearBtn) {
                clearBtn.addEventListener('click', function() {
                    searchInput.value = '';
                    searchInput.focus();
                });
            }
        }

        // Segment card interactions
        this.setupSegmentCards();
    },

    setupSegmentCards() {
        const segmentCards = document.querySelectorAll('.segment-card');
        
        segmentCards.forEach(card => {
            // Add click-to-expand functionality
            card.addEventListener('click', function(e) {
                // Don't trigger if clicking on links or buttons
                if (e.target.tagName === 'A' || e.target.tagName === 'BUTTON') {
                    return;
                }
                
                const cardBody = this.querySelector('.card-body');
                cardBody.classList.toggle('expanded');
                
                // Add visual feedback
                this.classList.toggle('selected');
            });

            // Add hover effects
            card.addEventListener('mouseenter', function() {
                this.style.transform = 'translateX(3px)';
            });

            card.addEventListener('mouseleave', function() {
                if (!this.classList.contains('selected')) {
                    this.style.transform = 'translateX(0)';
                }
            });
        });
    },

    setupKeyboardShortcuts() {
        document.addEventListener('keydown', (e) => {
            // Ctrl/Cmd + F for search
            if ((e.ctrlKey || e.metaKey) && e.key === 'f') {
                e.preventDefault();
                const searchInput = document.getElementById('searchInput');
                if (searchInput) {
                    searchInput.focus();
                    searchInput.select();
                }
            }

            // Escape to clear search
            if (e.key === 'Escape') {
                const searchInput = document.getElementById('searchInput');
                if (searchInput && searchInput.value) {
                    searchInput.value = '';
                    // Optional: auto-submit to clear results
                    // searchInput.closest('form').submit();
                }
            }
        });
    },

    // Utility functions
    highlightText(text, query) {
        if (!query) return text;
        
        const regex = new RegExp(`(${query})`, 'gi');
        return text.replace(regex, '<mark>$1</mark>');
    },

    // API calls
    async fetchStats() {
        try {
            const response = await fetch('/api/stats');
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Error fetching stats:', error);
            return null;
        }
    },

    async searchSegments(query, limit = 10) {
        try {
            const response = await fetch(`/api/search?q=${encodeURIComponent(query)}&limit=${limit}`);
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Error searching segments:', error);
            return null;
        }
    },

    // UI helpers
    showLoading(element) {
        if (element) {
            element.innerHTML = `
                <div class="text-center">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Caricamento...</span>
                    </div>
                </div>
            `;
        }
    },

    showError(element, message) {
        if (element) {
            element.innerHTML = `
                <div class="alert alert-danger" role="alert">
                    <i class="bi bi-exclamation-triangle me-2"></i>
                    ${message}
                </div>
            `;
        }
    },

    // Stats display helpers
    formatNumber(num) {
        return new Intl.NumberFormat().format(num);
    },

    createStatsHTML(stats) {
        return `
            <div class="row fade-in">
                <div class="col-md-6">
                    <h6><i class="bi bi-flag me-2"></i>Statistiche Inglese</h6>
                    <ul class="list-unstyled">
                        <li><strong>Parole totali:</strong> ${this.formatNumber(stats.word_stats.english.total_words)}</li>
                        <li><strong>Media per segmento:</strong> ${stats.word_stats.english.avg_words}</li>
                        <li><strong>Mediana:</strong> ${stats.word_stats.english.median_words}</li>
                        <li><strong>Range:</strong> ${stats.word_stats.english.min_words} - ${stats.word_stats.english.max_words}</li>
                    </ul>
                </div>
                <div class="col-md-6">
                    <h6><i class="bi bi-flag-fill me-2"></i>Statistiche Italiano</h6>
                    <ul class="list-unstyled">
                        <li><strong>Parole totali:</strong> ${this.formatNumber(stats.word_stats.italian.total_words)}</li>
                        <li><strong>Media per segmento:</strong> ${stats.word_stats.italian.avg_words}</li>
                        <li><strong>Mediana:</strong> ${stats.word_stats.italian.median_words}</li>
                        <li><strong>Range:</strong> ${stats.word_stats.italian.min_words} - ${stats.word_stats.italian.max_words}</li>
                    </ul>
                </div>
            </div>
            <hr>
            <div class="row fade-in">
                <div class="col-12">
                    <h6><i class="bi bi-bar-chart me-2"></i>Distribuzione Lunghezze</h6>
                    <div class="row g-3">
                        <div class="col-md-2 text-center">
                            <div class="badge bg-primary mb-1">${stats.length_distribution.very_short.count}</div>
                            <div class="small text-muted">Molto corti<br>(${stats.length_distribution.very_short.percentage}%)</div>
                        </div>
                        <div class="col-md-2 text-center">
                            <div class="badge bg-info mb-1">${stats.length_distribution.short.count}</div>
                            <div class="small text-muted">Corti<br>(${stats.length_distribution.short.percentage}%)</div>
                        </div>
                        <div class="col-md-2 text-center">
                            <div class="badge bg-success mb-1">${stats.length_distribution.medium.count}</div>
                            <div class="small text-muted">Medi<br>(${stats.length_distribution.medium.percentage}%)</div>
                        </div>
                        <div class="col-md-2 text-center">
                            <div class="badge bg-warning mb-1">${stats.length_distribution.long.count}</div>
                            <div class="small text-muted">Lunghi<br>(${stats.length_distribution.long.percentage}%)</div>
                        </div>
                        <div class="col-md-2 text-center">
                            <div class="badge bg-danger mb-1">${stats.length_distribution.very_long.count}</div>
                            <div class="small text-muted">Molto lunghi<br>(${stats.length_distribution.very_long.percentage}%)</div>
                        </div>
                    </div>
                </div>
            </div>
            <hr>
            <div class="row fade-in">
                <div class="col-md-6">
                    <h6><i class="bi bi-arrow-right me-2"></i>Rapporto di Espansione</h6>
                    <p class="mb-0">
                        <strong>${stats.expansion_ratio}</strong> 
                        <small class="text-muted">(Italiano/Inglese)</small>
                    </p>
                </div>
                <div class="col-md-6">
                    <h6><i class="bi bi-check-circle me-2"></i>Qualità</h6>
                    <small class="text-muted">
                        Traduzioni identiche: <strong>${stats.quality_indicators.identical_translations.count}</strong> (${stats.quality_indicators.identical_translations.percentage}%)
                    </small>
                </div>
            </div>
        `;
    }
};

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    TMExplorer.init();
});

// Export for global access
window.TMExplorer = TMExplorer;