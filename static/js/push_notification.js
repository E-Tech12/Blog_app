// Push Notifications for FUNAAB Hub

// Global functions
window.notificationPermissionGranted = false;

// Check if browser supports notifications
if ('Notification' in window) {
    console.log('Browser supports notifications');
} else {
    console.log('Browser does NOT support notifications');
}

// Request permission function
window.requestNotificationPermission = function() {
    Notification.requestPermission().then(function(permission) {
        if (permission === 'granted') {
            console.log('Notification permission granted');
            window.notificationPermissionGranted = true;
            localStorage.setItem('notifications_enabled', 'true');
            showWelcomeNotification();
            updateNotificationUI(true);
        } else if (permission === 'denied') {
            console.log('Notification permission denied');
            localStorage.setItem('notifications_enabled', 'false');
            window.notificationPermissionGranted = false;
            updateNotificationUI(false);
            alert('Notifications blocked. Please allow notifications in your browser settings.');
        }
    });
};

// Show welcome notification
function showWelcomeNotification() {
    if (Notification.permission === 'granted') {
        new Notification('🔔 FUNAAB Hub', {
            body: 'You will now receive updates about new posts and events! 🎓',
            icon: '/static/favicon.ico',
            tag: 'welcome'
        });
    }
}

// Update UI based on notification status
function updateNotificationUI(enabled) {
    const notifyBtn = document.getElementById('enableNotifications');
    const notifyWidgetBtn = document.getElementById('enableNotificationsWidget');
    
    if (notifyBtn) {
        if (enabled) {
            notifyBtn.innerHTML = '<i class="fas fa-bell-slash text-gray-600 dark:text-gray-400"></i>';
            notifyBtn.title = 'Disable Notifications';
        } else {
            notifyBtn.innerHTML = '<i class="fas fa-bell text-gray-600 dark:text-gray-400"></i>';
            notifyBtn.title = 'Enable Notifications';
        }
    }
    
    if (notifyWidgetBtn) {
        if (enabled) {
            notifyWidgetBtn.innerHTML = '<i class="fas fa-bell-slash mr-2"></i> Notifications On';
            notifyWidgetBtn.classList.remove('bg-funaab-green-600', 'hover:bg-funaab-green-700');
            notifyWidgetBtn.classList.add('bg-gray-500', 'hover:bg-gray-600');
        } else {
            notifyWidgetBtn.innerHTML = '<i class="fas fa-bell mr-2"></i> Enable Notifications';
            notifyWidgetBtn.classList.remove('bg-gray-500', 'hover:bg-gray-600');
            notifyWidgetBtn.classList.add('bg-funaab-green-600', 'hover:bg-funaab-green-700');
        }
    }
}

// Enable notifications
window.enableNotifications = function() {
    if (Notification.permission === 'granted') {
        localStorage.setItem('notifications_enabled', 'true');
        window.notificationPermissionGranted = true;
        updateNotificationUI(true);
        showWelcomeNotification();
    } else if (Notification.permission === 'default') {
        window.requestNotificationPermission();
    } else {
        alert('Please allow notifications in your browser settings to enable them.');
    }
};

// Disable notifications
window.disableNotifications = function() {
    localStorage.setItem('notifications_enabled', 'false');
    window.notificationPermissionGranted = false;
    updateNotificationUI(false);
    if (Notification.permission === 'granted') {
        new Notification('🔕 Notifications Disabled', {
            body: 'You have turned off notifications. You can re-enable them anytime.',
            icon: '/static/favicon.ico'
        });
    }
};

// Toggle notifications
window.toggleNotifications = function() {
    const isEnabled = localStorage.getItem('notifications_enabled') === 'true';
    if (isEnabled && Notification.permission === 'granted') {
        window.disableNotifications();
    } else {
        window.enableNotifications();
    }
};

// Check and restore notification status
window.initNotifications = function() {
    const savedStatus = localStorage.getItem('notifications_enabled');
    const notifyBtn = document.getElementById('enableNotifications');
    
    if (savedStatus === 'true' && Notification.permission === 'granted') {
        updateNotificationUI(true);
        window.notificationPermissionGranted = true;
    } else if (savedStatus === 'false') {
        updateNotificationUI(false);
        window.notificationPermissionGranted = false;
    } else if (Notification.permission === 'granted') {
        localStorage.setItem('notifications_enabled', 'true');
        updateNotificationUI(true);
        window.notificationPermissionGranted = true;
    } else {
        updateNotificationUI(false);
        window.notificationPermissionGranted = false;
    }
    
    // Add click handler to bell icon
    if (notifyBtn) {
        notifyBtn.addEventListener('click', function(e) {
            e.preventDefault();
            window.toggleNotifications();
        });
    }
};

// Send notification about new post (call this when admin creates post)
window.notifyNewPost = function(title, slug) {
    if (localStorage.getItem('notifications_enabled') === 'true' && Notification.permission === 'granted') {
        const notification = new Notification('📝 New Post on FUNAAB Hub', {
            body: `"${title}" - Click to read now!`,
            icon: '/static/favicon.ico',
            data: { url: `/post/${slug}` },
            requireInteraction: true,
            tag: `post-${slug}`
        });
        
        notification.onclick = function(e) {
            e.preventDefault();
            window.focus();
            window.location.href = this.data.url;
        };
    }
};

// Send notification about upcoming event
window.notifyEvent = function(title, date, location) {
    if (localStorage.getItem('notifications_enabled') === 'true' && Notification.permission === 'granted') {
        new Notification('📅 Upcoming Event', {
            body: `${title} on ${date} at ${location}. Don't miss it!`,
            icon: '/static/favicon.ico',
            tag: `event-${title}`
        });
    }
};

console.log('Push notifications script loaded');