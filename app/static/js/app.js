// Distant Expanse - Main Application JavaScript

class DistantExpanse {
    constructor() {
        this.currentTranscriptId = null;
        this.currentView = 'local-file';
        this.init();
    }

    init() {
        this.setupNavigation();
        this.setupLocalFileUpload();
        this.setupYouTube();
        this.setupRecorder();
        this.setupBatchProcessing();
        this.setupSearch();
        this.setupModals();
    }

    // Navigation
    setupNavigation() {
        const navItems = document.querySelectorAll('.nav-item:not(.disabled)');
        navItems.forEach(item => {
            item.addEventListener('click', () => {
                const view = item.dataset.view;
                this.switchView(view);
            });
        });
    }

    switchView(viewName) {
        // Update nav
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
        });
        document.querySelector(`[data-view="${viewName}"]`).classList.add('active');

        // Update view
        document.querySelectorAll('.view').forEach(view => {
            view.classList.remove('active');
        });
        document.getElementById(`${viewName}-view`).classList.add('active');

        this.currentView = viewName;
    }

    // Local File Upload
    setupLocalFileUpload() {
        const uploadZone = document.getElementById('uploadZone');
        const fileInput = document.getElementById('fileInput');
        const selectFileBtn = document.getElementById('selectFileBtn');

        // Click to select
        selectFileBtn.addEventListener('click', () => fileInput.click());
        uploadZone.addEventListener('click', (e) => {
            if (e.target === uploadZone || e.target.closest('.upload-icon, h3')) {
                fileInput.click();
            }
        });

        // File selection
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                this.handleFileUpload(e.target.files[0]);
            }
        });

        // Drag and drop
        uploadZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadZone.classList.add('drag-over');
        });

        uploadZone.addEventListener('dragleave', () => {
            uploadZone.classList.remove('drag-over');
        });

        uploadZone.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadZone.classList.remove('drag-over');
            if (e.dataTransfer.files.length > 0) {
                this.handleFileUpload(e.dataTransfer.files[0]);
            }
        });

        // Result actions
        document.getElementById('editBtn').addEventListener('click', () => {
            const content = document.getElementById('transcriptContent');
            const isEditing = content.contentEditable === 'true';
            content.contentEditable = !isEditing;
            document.getElementById('editBtn').textContent = isEditing ? 'Edit' : 'Save';
        });

        document.getElementById('copyBtn').addEventListener('click', () => {
            const text = document.getElementById('transcriptContent').textContent;
            navigator.clipboard.writeText(text);
            this.showNotification('Copied to clipboard!');
        });

        document.getElementById('exportBtn').addEventListener('click', () => {
            this.exportTranscript();
        });
    }

    async handleFileUpload(file) {
        // Show processing area
        document.getElementById('uploadZone').classList.add('hidden');
        document.getElementById('processingArea').classList.remove('hidden');
        document.getElementById('resultArea').classList.add('hidden');

        // Update file info
        document.getElementById('fileName').textContent = file.name;
        document.getElementById('fileSize').textContent = this.formatFileSize(file.size);

        try {
            // Upload file
            const formData = new FormData();
            formData.append('file', file);

            this.updateProgress(10, 'Uploading file...');

            const uploadResponse = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            if (!uploadResponse.ok) {
                const error = await uploadResponse.json();
                throw new Error(error.error || 'Upload failed');
            }

            const uploadData = await uploadResponse.json();
            this.currentTranscriptId = uploadData.transcript_id;

            this.updateProgress(30, 'File uploaded. Starting transcription...');

            // Start transcription
            const transcribeResponse = await fetch('/api/transcribe', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    transcript_id: this.currentTranscriptId
                })
            });

            if (!transcribeResponse.ok) {
                const error = await transcribeResponse.json();
                throw new Error(error.error || 'Transcription failed');
            }

            this.updateProgress(90, 'Processing complete...');

            const transcriptData = await transcribeResponse.json();
            this.updateProgress(100, 'Done!');

            // Show results
            setTimeout(() => {
                this.displayTranscript(transcriptData.transcript);
            }, 500);

        } catch (error) {
            console.error('Error:', error);
            this.showError(error.message);
            this.resetUploadArea();
        }
    }

    updateProgress(percent, message) {
        document.getElementById('progressFill').style.width = `${percent}%`;
        document.getElementById('progressText').textContent = message;
    }

    displayTranscript(transcript) {
        document.getElementById('processingArea').classList.add('hidden');
        document.getElementById('resultArea').classList.remove('hidden');

        const content = document.getElementById('transcriptContent');
        content.textContent = transcript.content;

        // Update metadata
        const words = transcript.content.split(/\s+/).length;
        document.getElementById('wordCount').textContent = `${words} words`;
        document.getElementById('duration').textContent = this.formatDuration(transcript.duration);
        document.getElementById('language').textContent = transcript.language || 'Unknown';
    }

    async exportTranscript() {
        const format = document.getElementById('exportFormat').value;

        try {
            const response = await fetch(`/api/transcripts/${this.currentTranscriptId}/export`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ format })
            });

            if (!response.ok) {
                throw new Error('Export failed');
            }

            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `transcript.${format}`;
            a.click();
            window.URL.revokeObjectURL(url);

            this.showNotification('Exported successfully!');

        } catch (error) {
            console.error('Error:', error);
            this.showError(error.message);
        }
    }

    // YouTube
    setupYouTube() {
        document.getElementById('processYoutubeBtn').addEventListener('click', () => {
            this.processYouTube();
        });
    }

    async processYouTube() {
        const url = document.getElementById('youtubeUrl').value.trim();

        if (!url) {
            this.showError('Please enter a YouTube URL');
            return;
        }

        try {
            const response = await fetch('/api/youtube', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url })
            });

            if (!response.ok) {
                const error = await response.json();
                throw new Error(error.error || 'Processing failed');
            }

            const data = await response.json();
            this.currentTranscriptId = data.transcript_id;

            // Show video info
            const infoDiv = document.getElementById('youtubeInfo');
            infoDiv.classList.remove('hidden');

            document.getElementById('videoThumbnail').src = data.info.thumbnail;
            document.getElementById('videoTitle').textContent = data.info.title;
            document.getElementById('videoUploader').textContent = data.info.uploader;
            document.getElementById('videoDuration').textContent = `Duration: ${this.formatDuration(data.info.duration)}`;

            this.showNotification('Video downloaded! Starting transcription...');

            // Auto-transcribe
            this.transcribeById(this.currentTranscriptId);

        } catch (error) {
            console.error('Error:', error);
            this.showError(error.message);
        }
    }

    async transcribeById(transcriptId) {
        try {
            const response = await fetch('/api/transcribe', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ transcript_id: transcriptId })
            });

            if (!response.ok) {
                throw new Error('Transcription failed');
            }

            const data = await response.json();
            this.showNotification('Transcription complete!');

        } catch (error) {
            console.error('Error:', error);
            this.showError(error.message);
        }
    }

    // Recorder
    setupRecorder() {
        document.getElementById('recordBtn').addEventListener('click', () => {
            this.showNotification('Recording feature coming soon!');
        });
    }

    // Batch Processing
    setupBatchProcessing() {
        document.getElementById('selectMultipleBtn').addEventListener('click', () => {
            document.getElementById('multipleFilesInput').click();
        });

        document.getElementById('multipleFilesInput').addEventListener('change', (e) => {
            this.handleBatchUpload(Array.from(e.target.files));
        });
    }

    async handleBatchUpload(files) {
        this.showNotification(`Processing ${files.length} files...`);

        for (const file of files) {
            // Process each file
            // For MVP, we'll show a simple message
            console.log('Processing:', file.name);
        }
    }

    // Search
    setupSearch() {
        const searchBtn = document.getElementById('searchBtn');
        const searchInput = document.getElementById('searchInput');

        searchBtn.addEventListener('click', () => this.performSearch());
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.performSearch();
            }
        });

        document.getElementById('recentTranscripts').addEventListener('click', () => {
            this.showTranscriptsList();
        });
    }

    async performSearch() {
        const query = document.getElementById('searchInput').value.trim();

        if (!query) return;

        try {
            const response = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
            const data = await response.json();

            console.log('Search results:', data.results);
            this.showNotification(`Found ${data.results.length} results`);

        } catch (error) {
            console.error('Search error:', error);
        }
    }

    // Modals
    setupModals() {
        document.getElementById('closeModal').addEventListener('click', () => {
            this.hideModal();
        });

        document.getElementById('transcriptsModal').addEventListener('click', (e) => {
            if (e.target.id === 'transcriptsModal') {
                this.hideModal();
            }
        });
    }

    async showTranscriptsList() {
        try {
            const response = await fetch('/api/transcripts');
            const data = await response.json();

            const listDiv = document.getElementById('transcriptsList');
            listDiv.innerHTML = '';

            if (data.transcripts.length === 0) {
                listDiv.innerHTML = '<p>No transcripts yet</p>';
            } else {
                data.transcripts.forEach(transcript => {
                    const item = document.createElement('div');
                    item.className = 'transcript-item';
                    item.innerHTML = `
                        <h4>${transcript.original_filename}</h4>
                        <p>${transcript.language || 'Unknown'} • ${this.formatDuration(transcript.duration)}</p>
                    `;
                    item.addEventListener('click', () => {
                        this.loadTranscript(transcript.id);
                        this.hideModal();
                    });
                    listDiv.appendChild(item);
                });
            }

            document.getElementById('transcriptsModal').classList.remove('hidden');

        } catch (error) {
            console.error('Error:', error);
        }
    }

    async loadTranscript(id) {
        try {
            const response = await fetch(`/api/transcripts/${id}`);
            const transcript = await response.json();

            this.currentTranscriptId = id;
            this.switchView('local-file');
            this.displayTranscript(transcript);

        } catch (error) {
            console.error('Error:', error);
        }
    }

    hideModal() {
        document.getElementById('transcriptsModal').classList.add('hidden');
    }

    // Utilities
    formatFileSize(bytes) {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
        return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
    }

    formatDuration(seconds) {
        if (!seconds) return '0:00';
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor((seconds % 3600) / 60);
        const secs = Math.floor(seconds % 60);

        if (hours > 0) {
            return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
        }
        return `${minutes}:${secs.toString().padStart(2, '0')}`;
    }

    showNotification(message) {
        // Simple console notification for MVP
        console.log('Notification:', message);
        // TODO: Implement toast notification UI
    }

    showError(message) {
        console.error('Error:', message);
        alert('Error: ' + message);
    }

    resetUploadArea() {
        document.getElementById('uploadZone').classList.remove('hidden');
        document.getElementById('processingArea').classList.add('hidden');
        document.getElementById('resultArea').classList.add('hidden');
    }
}

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    window.app = new DistantExpanse();
});
