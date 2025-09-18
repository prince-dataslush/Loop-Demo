class JSONOptimizer {
    constructor() {
        this.originalData = null;
        this.songSlug = null;
        this.currentUrl = null;
        this.initializeEventListeners();
    }

    initializeEventListeners() {
        // URL input and scrape button
        const urlInput = document.getElementById('url-input');
        const scrapeBtn = document.getElementById('scrape-btn');
        const optimizeBtn = document.getElementById('optimize-btn');
        const downloadBtn = document.getElementById('download-btn');

        // Handle Enter key in URL input
        urlInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.handleScrape();
            }
        });

        // Handle scrape button click
        scrapeBtn.addEventListener('click', () => {
            this.handleScrape();
        });

        // Handle optimize button click
        optimizeBtn.addEventListener('click', () => {
            this.handleOptimize();
        });

        // Handle download button click
        downloadBtn.addEventListener('click', () => {
            this.handleDownload();
        });

        // Copy button functionality
        document.addEventListener('click', (e) => {
            if (e.target.classList.contains('copy-btn')) {
                this.copyToClipboard(e.target.dataset.target);
            }
        });
    }

    async handleScrape() {
        const urlInput = document.getElementById('url-input');
        const scrapeBtn = document.getElementById('scrape-btn');
        const errorDiv = document.getElementById('url-error');
        const jsonSection = document.getElementById('json-section');
        
        const url = urlInput.value.trim();
        
        // Validate URL
        if (!url) {
            this.showError('Please enter a URL');
            return;
        }

        if (!url.includes('loopcommunity.com/songs/')) {
            this.showError('Please enter a valid Loop Community song URL');
            return;
        }

        // Hide error and show loading
        this.hideError();
        this.setButtonLoading(scrapeBtn, true);
        this.showLoadingOverlay('Fetching original JSON data...');

        try {
            const response = await fetch('/api/scrape', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ url: url })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to scrape data');
            }

            // Store the data
            this.originalData = data.original_data;
            this.songSlug = data.song_slug;
            this.currentUrl = url;

            // Display the original JSON
            this.displayOriginalJSON(data.original_data);
            
            // Show the JSON section and enable optimize button
            jsonSection.style.display = 'block';
            document.getElementById('optimize-btn').disabled = false;

            // Scroll to JSON section
            jsonSection.scrollIntoView({ behavior: 'smooth' });

        } catch (error) {
            this.showError(error.message);
        } finally {
            this.setButtonLoading(scrapeBtn, false);
            this.hideLoadingOverlay();
        }
    }

    async handleOptimize() {
        const optimizeBtn = document.getElementById('optimize-btn');
        
        if (!this.originalData || !this.songSlug || !this.currentUrl) {
            this.showError('Please scrape the original data first');
            return;
        }

        this.setButtonLoading(optimizeBtn, true);
        this.showLoadingOverlay('Optimizing JSON with AI... This may take a moment.');

        try {
            const response = await fetch('/api/optimize', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    original_data: this.originalData,
                    url: this.currentUrl,
                    song_slug: this.songSlug
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || 'Failed to optimize data');
            }

            // Display the full optimized JSON and SEO changes
            this.displayOptimizedJSON(data.full_optimized_json);
            // Display themes first
            if (data.optimized_data && data.optimized_data.themes_and_categories) {
                this.displayThemes(data.optimized_data.themes_and_categories);
            }
            // Display scripture passages second
            if (data.optimized_data && data.optimized_data.relevant_scriptures) {
                this.displayScriptures(data.optimized_data.relevant_scriptures);
            }
            // Display song summary third
            if (data.optimized_data && data.optimized_data.song_summary) {
                this.displaySongSummary(data.optimized_data.song_summary);
            }
            // Display SEO comparison results last
            this.displaySEOComparison(data.seo_comparison);

        } catch (error) {
            this.showError(error.message);
        } finally {
            this.setButtonLoading(optimizeBtn, false);
            this.hideLoadingOverlay();
        }
    }

    displayOriginalJSON(data) {
        const codeElement = document.getElementById('original-json');
        const formattedJSON = JSON.stringify(data, null, 2);
        
        codeElement.textContent = formattedJSON;
        
        // Apply syntax highlighting
        if (window.Prism) {
            Prism.highlightElement(codeElement);
        }
    }

    displayOptimizedJSON(data) {
        const codeElement = document.getElementById('optimized-json');
        const placeholder = document.getElementById('optimization-placeholder');
        const copyBtn = document.querySelector('[data-target="optimized-json"]');
        const downloadBtn = document.getElementById('download-btn');
        
        const formattedJSON = JSON.stringify(data, null, 2);
        
        // Hide placeholder and show JSON
        placeholder.style.display = 'none';
        codeElement.parentElement.style.display = 'block';
        copyBtn.style.display = 'block';
        downloadBtn.style.display = 'block';
        
        codeElement.textContent = formattedJSON;
        
        // Apply syntax highlighting
        if (window.Prism) {
            Prism.highlightElement(codeElement);
        }
    }

    displaySEOComparison(comparisonData) {
        const seoSection = document.getElementById('seo-changes-section');
        const seoGrid = document.getElementById('seo-changes-grid');
        
        // Clear existing content
        seoGrid.innerHTML = '';
        
        if (comparisonData.error) {
            seoGrid.innerHTML = `<div class="error-message">Error loading comparison data: ${comparisonData.error}</div>`;
            seoSection.style.display = 'block';
            return;
        }
        
        // Overall score card removed as per user request
        
        // Create cards for each SEO improvement
        if (comparisonData.seo_improvements && Array.isArray(comparisonData.seo_improvements)) {
            comparisonData.seo_improvements.forEach(improvement => {
                const card = this.createSEOImprovementCard(improvement);
                seoGrid.appendChild(card);
            });
        }
        
        // Create key benefits card
        if (comparisonData.key_benefits && Array.isArray(comparisonData.key_benefits)) {
            const benefitsCard = this.createKeyBenefitsCard(comparisonData.key_benefits);
            seoGrid.appendChild(benefitsCard);
        }
        
        // Show the SEO changes section
        seoSection.style.display = 'block';
        
        // Scroll to SEO section
        setTimeout(() => {
            seoSection.scrollIntoView({ behavior: 'smooth' });
        }, 500);
    }

    displaySEOChanges(seoChanges) {
        // Legacy function - kept for compatibility
        this.displaySEOComparison(seoChanges);
    }

    createOverallScoreCard(scoreData) {
        const card = document.createElement('div');
        card.className = 'seo-change-card overall-score-card';
        
        const beforeScore = scoreData.before || 'N/A';
        const afterScore = scoreData.after || 'N/A';
        const improvement = scoreData.improvement || 'N/A';
        
        card.innerHTML = `
            <div class="seo-change-header">
                Overall SEO Score Improvement
            </div>
            <div class="seo-change-content">
                <div class="score-comparison">
                    <div class="score-item">
                        <span class="score-label">Before:</span>
                        <span class="score-value before">${beforeScore}</span>
                    </div>
                    <div class="score-arrow">→</div>
                    <div class="score-item">
                        <span class="score-label">After:</span>
                        <span class="score-value after">${afterScore}</span>
                    </div>
                </div>
                <div class="improvement-badge">
                    ${improvement} improvement
                </div>
            </div>
        `;
        
        return card;
    }

    createSEOImprovementCard(improvement) {
        const card = document.createElement('div');
        card.className = 'seo-change-card improvement-card';
        
        card.innerHTML = `
            <div class="seo-change-header">
                ${improvement.category || 'SEO Improvement'}
            </div>
            <div class="seo-change-content">
                <div class="improvement-description">
                    ${improvement.improvement || 'No description available'}
                </div>
                ${improvement.before ? `
                    <div class="before-after">
                        <div class="before-section">
                            <strong>Before:</strong> ${this.formatSEOValue(improvement.before)}
                        </div>
                        <div class="after-section">
                            <strong>After:</strong> ${this.formatSEOValue(improvement.after)}
                        </div>
                    </div>
                ` : ''}
                <div class="impact-info">
                    <div class="impact-description">${improvement.impact || 'SEO Enhancement'}</div>
                </div>
            </div>
        `;
        
        return card;
    }

    displayScriptures(scriptures) {
        const scripturesSection = document.getElementById('scriptures-section');
        const scripturesGrid = document.getElementById('scriptures-grid');
        
        // Clear existing content
        scripturesGrid.innerHTML = '';
        
        if (!scriptures || !Array.isArray(scriptures) || scriptures.length === 0) {
            scripturesSection.style.display = 'none';
            return;
        }
        
        // Create scripture cards
        scriptures.forEach(scripture => {
            const scriptureCard = document.createElement('div');
            scriptureCard.className = 'scripture-card';
            
            scriptureCard.innerHTML = `
                <div class="scripture-reference">${scripture.reference}</div>
                <div class="scripture-text">"${scripture.text}"</div>
                <div class="scripture-connection">${scripture.connection}</div>
            `;
            
            scripturesGrid.appendChild(scriptureCard);
        });
        
        // Show the scriptures section
        scripturesSection.style.display = 'block';
        
        // Scroll to scriptures section
        setTimeout(() => {
            scripturesSection.scrollIntoView({ behavior: 'smooth' });
        }, 400);
    }

    displaySongSummary(summary) {
        const summarySection = document.getElementById('song-summary-section');
        const summaryContent = document.getElementById('summary-content');
        
        if (!summary || summary.trim() === '') {
            summarySection.style.display = 'none';
            return;
        }
        
        summaryContent.textContent = summary;
        summarySection.style.display = 'block';
        
        // Scroll to summary section
        setTimeout(() => {
            summarySection.scrollIntoView({ behavior: 'smooth' });
        }, 600);
    }

    displayThemes(themes) {
        const themesSection = document.getElementById('themes-section');
        const themesGrid = document.getElementById('themes-grid');
        
        // Clear existing content
        themesGrid.innerHTML = '';
        
        if (!themes || !Array.isArray(themes) || themes.length === 0) {
            themesSection.style.display = 'none';
            return;
        }
        
        // Create theme tags
        themes.forEach((theme, index) => {
            const themeTag = document.createElement('div');
            themeTag.className = 'theme-tag';
            
            // Add different classes for visual variety
            if (index === 0) {
                themeTag.classList.add('primary');
            } else if (index === 1) {
                themeTag.classList.add('secondary');
            }
            
            themeTag.textContent = theme;
            themesGrid.appendChild(themeTag);
        });
        
        // Show the themes section
        themesSection.style.display = 'block';
        
        // Scroll to themes section
        setTimeout(() => {
            themesSection.scrollIntoView({ behavior: 'smooth' });
        }, 300);
    }

    createKeyBenefitsCard(benefits) {
        const card = document.createElement('div');
        card.className = 'seo-change-card benefits-card';
        
        const benefitsList = benefits.map(benefit => `<li>${benefit}</li>`).join('');
        
        card.innerHTML = `
            <div class="seo-change-header">
                Key SEO Benefits
            </div>
            <div class="seo-change-content">
                <ul class="benefits-list">
                    ${benefitsList}
                </ul>
            </div>
        `;
        
        return card;
    }

    createSEOChangeCard(key, change) {
        const card = document.createElement('div');
        card.className = 'seo-change-card';
        
        const title = this.formatSEOTitle(key);
        const impact = this.getSEOImpact(key);
        
        card.innerHTML = `
            <div class="seo-change-header">
                ${title}
            </div>
            <div class="seo-change-content">
                <div class="seo-change-description">
                    ${change.description}
                </div>
                <div class="seo-change-value">
                    ${this.formatSEOValue(change.value)}
                </div>
                <div class="seo-impact-badge">
                    ${impact}
                </div>
            </div>
        `;
        
        return card;
    }

    formatSEOTitle(key) {
        const titles = {
            'page_title': 'Page Title Optimization',
            'meta_description': 'Meta Description Enhancement',
            'image_alt_text': 'Image Alt Text Improvement',
            'seo_content_body': 'Content Body Optimization',
            'internal_linking_suggestions': 'Internal Linking Strategy',
            'json_ld_schema': 'Structured Data Schema'
        };
        return titles[key] || key;
    }

    getSEOImpact(key) {
        const impacts = {
            'page_title': 'High Impact - Search Rankings',
            'meta_description': 'High Impact - Click-Through Rate',
            'image_alt_text': 'Medium Impact - Accessibility & SEO',
            'seo_content_body': 'Medium Impact - On-Page SEO',
            'internal_linking_suggestions': 'Medium Impact - Site Navigation',
            'json_ld_schema': 'High Impact - Rich Snippets'
        };
        return impacts[key] || 'SEO Enhancement';
    }

    formatSEOValue(value) {
        if (typeof value === 'string') {
            return value.trim();
        } else if (Array.isArray(value)) {
            return JSON.stringify(value, null, 2).trim();
        } else if (typeof value === 'object') {
            return JSON.stringify(value, null, 2).trim();
        }
        return String(value).trim();
    }

    async handleDownload() {
        if (!this.songSlug) {
            this.showError('No optimized data available for download');
            return;
        }

        try {
            const response = await fetch(`/api/download/${this.songSlug}`);
            
            if (!response.ok) {
                throw new Error('Failed to download file');
            }

            // Create download link
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${this.songSlug}_optimized.json`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

        } catch (error) {
            this.showError('Failed to download file: ' + error.message);
        }
    }

    showError(message) {
        const errorDiv = document.getElementById('url-error');
        errorDiv.textContent = message;
        errorDiv.style.display = 'block';
    }

    hideError() {
        const errorDiv = document.getElementById('url-error');
        errorDiv.style.display = 'none';
    }

    setButtonLoading(button, isLoading) {
        if (isLoading) {
            button.originalText = button.textContent;
            button.textContent = 'Loading...';
            button.disabled = true;
        } else {
            button.textContent = button.originalText || button.textContent.replace('Loading...', 'Fetch JSON');
            button.disabled = false;
        }
    }

    showLoadingOverlay(message) {
        const overlay = document.getElementById('loading-overlay');
        const loadingText = document.getElementById('loading-text');
        
        loadingText.textContent = message;
        overlay.style.display = 'flex';
    }

    hideLoadingOverlay() {
        const overlay = document.getElementById('loading-overlay');
        overlay.style.display = 'none';
    }

    async copyToClipboard(targetId) {
        const element = document.getElementById(targetId);
        const text = element.textContent;
        
        try {
            await navigator.clipboard.writeText(text);
            
            // Show feedback
            const copyBtn = document.querySelector(`[data-target="${targetId}"]`);
            const originalText = copyBtn.textContent;
            copyBtn.textContent = 'Copied!';
            copyBtn.style.background = '#00bcd4';
            
            setTimeout(() => {
                copyBtn.textContent = originalText;
                copyBtn.style.background = '#404040';
            }, 2000);
            
        } catch (error) {
            console.error('Failed to copy to clipboard:', error);
            
            // Fallback: select the text
            const range = document.createRange();
            range.selectNodeContents(element);
            const selection = window.getSelection();
            selection.removeAllRanges();
            selection.addRange(range);
            
            // Show feedback
            const copyBtn = document.querySelector(`[data-target="${targetId}"]`);
            const originalText = copyBtn.textContent;
            copyBtn.textContent = 'Selected';
            
            setTimeout(() => {
                copyBtn.textContent = originalText;
            }, 2000);
        }
    }
}

// Initialize the application when the DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new JSONOptimizer();
});

// Handle any global errors
window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
});

// Handle unhandled promise rejections
window.addEventListener('unhandledrejection', (event) => {
    console.error('Unhandled promise rejection:', event.reason);
});
