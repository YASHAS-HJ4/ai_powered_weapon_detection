// Global state
let lastDetectionCount = 0;
let alertSound = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 AI Weapon Detection System Initialized');
    
    // Start polling for detections
    startDetectionPolling();
    
    // Load initial logs
    loadDetectionLogs();
    
    // Setup refresh button
    document.getElementById('refresh-logs')?.addEventListener('click', loadDetectionLogs);
    
    // Try to load alert sound (optional)
    try {
        alertSound = new Audio('/static/alert.mp3');
    } catch(e) {
        console.log('Alert sound not available');
    }
});

/**
 * Poll for new detections every 500ms
 */
function startDetectionPolling() {
    setInterval(async () => {
        try {
            const response = await fetch('/detections');
            const data = await response.json();
            
            updateDetectionDisplay(data);
            
            // Check for new threats
            if (data.count > 0 && data.count > lastDetectionCount) {
                triggerAlert();
            }
            
            lastDetectionCount = data.count;
            
        } catch (error) {
            console.error('Error fetching detections:', error);
        }
    }, 500);
}

/**
 * Update the detection display panel
 */
function updateDetectionDisplay(data) {
    const detectionsList = document.getElementById('detections-list');
    const indicator = document.getElementById('detection-indicator');
    
    if (!detectionsList || !indicator) return;
    
    // Update indicator
    if (data.count > 0) {
        indicator.className = 'indicator threat';
        indicator.innerHTML = `
            <span class="indicator-dot"></span>
            <span class="indicator-text">⚠️ WEAPON DETECTED!</span>
        `;
    } else {
        indicator.className = 'indicator safe';
        indicator.innerHTML = `
            <span class="indicator-dot"></span>
            <span class="indicator-text">No Threats Detected</span>
        `;
    }
    
    // Update detections list
    if (data.detections && data.detections.length > 0) {
        detectionsList.innerHTML = data.detections.map(detection => `
            <div class="detection-item weapon">
                <div class="detection-header">
                    <span class="weapon-type">🔴 ${detection.class}</span>
                    <span class="confidence">${(detection.confidence * 100).toFixed(1)}%</span>
                </div>
                <div class="detection-time">
                    Detected at: ${new Date(detection.timestamp).toLocaleTimeString()}
                </div>
            </div>
        `).join('');
    } else {
        detectionsList.innerHTML = '<p class="no-detections">No weapons detected</p>';
    }
}

/**
 * Load detection logs from database
 */
async function loadDetectionLogs() {
    try {
        const response = await fetch('/detection_logs');
        const data = await response.json();
        
        const tbody = document.getElementById('logs-tbody');
        if (!tbody) return;
        
        if (data.logs && data.logs.length > 0) {
            tbody.innerHTML = data.logs.map(log => `
                <tr>
                    <td>${new Date(log.timestamp).toLocaleString()}</td>
                    <td>${log.camera_id || 'CAM_001'}</td>
                    <td>${log.class}</td>
                    <td>${(log.confidence * 100).toFixed(1)}%</td>
                    <td><span class="badge detected">Detected</span></td>
                </tr>
            `).join('');
        } else {
            tbody.innerHTML = '<tr><td colspan="5" class="no-data">No logs available</td></tr>';
        }
        
    } catch (error) {
        console.error('Error loading logs:', error);
    }
}

/**
 * Trigger alert when weapon is detected
 */
function triggerAlert() {
    // Visual alert (already handled by indicator)
    
    // Play sound if available
    if (alertSound) {
        alertSound.play().catch(e => console.log('Could not play alert sound'));
    }
    
    // Browser notification (if permitted)
    if ('Notification' in window && Notification.permission === 'granted') {
        new Notification('⚠️ Weapon Detected!', {
            body: 'A weapon has been detected in the video feed.',
            icon: '/static/img/alert-icon.png'
        });
    }
    
    console.log('🚨 ALERT: Weapon detected!');
}