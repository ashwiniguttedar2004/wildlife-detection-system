/**
 * Wildlife Detection System - Main JavaScript
 */

// Global application state
const AppState = {
    isConnected: false,
    isDetecting: false,
    detections: [],
    alerts: [],
    settings: {}
};

// ============================================================================
// API Helper Functions
// ============================================================================

/**
 * Make API request with error handling
 */
async function apiRequest(endpoint, options = {}) {
    try {
        const response = await fetch(endpoint, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API Request failed:', error);
        throw error;
    }
}

/**
 * GET request helper
 */
async function apiGet(endpoint) {
    return apiRequest(endpoint);
}

/**
 * POST request helper
 */
async function apiPost(endpoint, data) {
    return apiRequest(endpoint, {
        method: 'POST',
        body: JSON.stringify(data)
    });
}

// ============================================================================
// WebSocket Management
// ============================================================================

/**
 * Initialize WebSocket connection
 */
function initializeWebSocket() {
    if (!window.io) {
        console.warn('Socket.IO not loaded');
        return;
    }
    
    window.socket = io();
    
    socket.on('connect', () => {
        console.log('✓ Connected to server');
        AppState.isConnected = true;
        updateConnectionStatus(true);
    });
    
    socket.on('disconnect', () => {
        console.log('✗ Disconnected from server');
        AppState.isConnected = false;
        updateConnectionStatus(false);
    });
    
    socket.on('detection', (data) => {
        console.log('🎯 Detection event:', data);
        handleDetectionEvent(data);
    });
    
    socket.on('alert', (data) => {
        console.log('🚨 Alert event:', data);
        handleAlertEvent(data);
    });
    
    socket.on('status', (data) => {
        console.log('📊 Status update:', data);
        handleStatusUpdate(data);
    });
    
    socket.on('error', (data) => {
        console.error('❌ Error:', data);
        showError(data.message);
    });
}

/**
 * Update connection status UI
 */
function updateConnectionStatus(connected) {
    const statusElements = document.querySelectorAll('.status-dot');
    
    statusElements.forEach(dot => {
        if (connected) {
            dot.classList.add('online');
            dot.classList.remove('offline');
        } else {
            dot.classList.add('offline');
            dot.classList.remove('online');
        }
    });
}

/**
 * Handle detection event from server
 */
function handleDetectionEvent(data) {
    // Add to detections list
    AppState.detections.unshift(data);
    
    // Keep only last 100 detections
    if (AppState.detections.length > 100) {
        AppState.detections = AppState.detections.slice(0, 100);
    }
    
    // Show notification
    showNotification('Animal Detected!', `${data.animal_type} detected with ${(data.confidence * 100).toFixed(1)}% confidence`);
    
    // Play alert sound
    playAlertSound();
}

/**
 * Handle alert event from server
 */
function handleAlertEvent(data) {
    // Add to alerts list
    AppState.alerts.unshift(data);
    
    // Keep only last 100 alerts
    if (AppState.alerts.length > 100) {
        AppState.alerts = AppState.alerts.slice(0, 100);
    }
    
    // Show notification
    showNotification('Alert Sent!', `Alert sent via ${data.alert_type}`);
}

/**
 * Handle status update from server
 */
function handleStatusUpdate(data) {
    console.log('Status updated:', data);
}

// ============================================================================
// Notification System
// ============================================================================

/**
 * Show browser notification
 */
function showNotification(title, message) {
    // Check if notifications are supported
    if (!('Notification' in window)) {
        console.log('Browser notifications not supported');
        return;
    }
    
    // Request permission if needed
    if (Notification.permission === 'granted') {
        new Notification(title, {
            body: message,
            icon: '/static/images/icon.png'
        });
    } else if (Notification.permission !== 'denied') {
        Notification.requestPermission().then(permission => {
            if (permission === 'granted') {
                new Notification(title, {
                    body: message,
                    icon: '/static/images/icon.png'
                });
            }
        });
    }
    
    // Also show in-page notification
    showInPageNotification(title, message);
}

/**
 * Show in-page notification toast
 */
function showInPageNotification(title, message) {
    const notification = document.createElement('div');
    notification.className = 'notification-toast';
    notification.innerHTML = `
        <div class="notification-content">
            <h4>${title}</h4>
            <p>${message}</p>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    // Animate in
    setTimeout(() => notification.classList.add('show'), 10);
    
    // Remove after 5 seconds
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => notification.remove(), 300);
    }, 5000);
}

// ============================================================================
// Alert Sound System
// ============================================================================

/**
 * Play alert sound
 */
function playAlertSound() {
    // Create audio context
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    
    // Create oscillator
    const oscillator = audioContext.createOscillator();
    const gainNode = audioContext.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(audioContext.destination);
    
    // Configure sound
    oscillator.frequency.value = 800;
    oscillator.type = 'sine';
    
    // Play sound
    gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);
    
    oscillator.start(audioContext.currentTime);
    oscillator.stop(audioContext.currentTime + 0.5);
}

// ============================================================================
// Data Loading Functions
// ============================================================================

/**
 * Load recent detections
 */
async function loadDetections(limit = 50) {
    try {
        const detections = await apiGet(`/api/detections?limit=${limit}`);
        AppState.detections = detections;
        return detections;
    } catch (error) {
        console.error('Error loading detections:', error);
        return [];
    }
}

/**
 * Load alerts
 */
async function loadAlerts(limit = 100) {
    try {
        const alerts = await apiGet(`/api/alerts?limit=${limit}`);
        AppState.alerts = alerts;
        return alerts;
    } catch (error) {
        console.error('Error loading alerts:', error);
        return [];
    }
}

/**
 * Load statistics
 */
async function loadStatistics() {
    try {
        const stats = await apiGet('/api/statistics');
        return stats;
    } catch (error) {
        console.error('Error loading statistics:', error);
        return null;
    }
}

/**
 * Load system status
 */
async function loadSystemStatus() {
    try {
        const status = await apiGet('/api/services/status');
        return status;
    } catch (error) {
        console.error('Error loading system status:', error);
        return null;
    }
}

// ============================================================================
// Utility Functions
// ============================================================================

/**
 * Format timestamp to relative time
 */
function formatTimeAgo(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const seconds = Math.floor((now - date) / 1000);
    
    const intervals = {
        year: 31536000,
        month: 2592000,
        week: 604800,
        day: 86400,
        hour: 3600,
        minute: 60
    };
    
    for (const [unit, secondsInUnit] of Object.entries(intervals)) {
        const interval = Math.floor(seconds / secondsInUnit);
        if (interval >= 1) {
            return `${interval} ${unit}${interval > 1 ? 's' : ''} ago`;
        }
    }
    
    return 'Just now';
}

/**
 * Format datetime for display
 */
function formatDateTime(timestamp) {
    const date = new Date(timestamp);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Capitalize first letter
 */
function capitalizeFirst(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

/**
 * Get animal emoji
 */
function getAnimalEmoji(animal) {
    const emojis = {
        'deer': '🦌',
        'cow': '🐄',
        'dog': '🐕',
        'elephant': '🐘',
        'bear': '🐻',
        'horse': '🐴',
        'sheep': '🐑',
        'cat': '🐱',
        'bird': '🐦',
        'zebra': '🦓',
        'giraffe': '🦒'
    };
    return emojis[animal.toLowerCase()] || '🦌';
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * Show error message
 */
function showError(message) {
    console.error('Error:', message);
    
    // Show in-page error
    showInPageNotification('Error', message);
}

// ============================================================================
// Initialization
// ============================================================================

/**
 * Initialize application when DOM is ready
 */
document.addEventListener('DOMContentLoaded', function() {
    // Initialize WebSocket
    initializeWebSocket();
    
    // Request notification permission
    if ('Notification' in window && Notification.permission === 'default') {
        Notification.requestPermission();
    }
    
    console.log('🦌 Wildlife Detection System initialized');
});

// Export functions for use in other scripts
window.WildlifeDetection = {
    loadDetections,
    loadAlerts,
    loadStatistics,
    loadSystemStatus,
    playAlertSound,
    showNotification
};
