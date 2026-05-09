// FUNAAB Hub Push Notifications
const applicationServerPublicKey = 'YOUR_VAPID_PUBLIC_KEY_HERE';

let isSubscribed = false;
let swRegistration = null;

function urlB64ToUint8Array(base64String) {
    const padding = '='.repeat((4 - base64String.length % 4) % 4);
    const base64 = (base64String + padding)
        .replace(/\-/g, '+')
        .replace(/_/g, '/');
    const rawData = window.atob(base64);
    const outputArray = new Uint8Array(rawData.length);
    for (let i = 0; i < rawData.length; ++i) {
        outputArray[i] = rawData.charCodeAt(i);
    }
    return outputArray;
}

function updateUI() {
    const subscribeBtn = document.getElementById('enableNotifications');
    const widgetBtn = document.getElementById('enableNotificationsWidget');
    
    if (isSubscribed) {
        if (subscribeBtn) {
            subscribeBtn.innerHTML = '<i class="fas fa-bell-slash text-gray-600 dark:text-gray-400"></i>';
            subscribeBtn.title = 'Disable Notifications';
        }
        if (widgetBtn) {
            widgetBtn.innerHTML = '<i class="fas fa-bell-slash mr-2"></i> Notifications On';
            widgetBtn.classList.remove('bg-funaab-green-600', 'hover:bg-funaab-green-700');
            widgetBtn.classList.add('bg-gray-500', 'hover:bg-gray-600');
        }
    } else {
        if (subscribeBtn) {
            subscribeBtn.innerHTML = '<i class="fas fa-bell text-gray-600 dark:text-gray-400"></i>';
            subscribeBtn.title = 'Enable Notifications';
        }
        if (widgetBtn) {
            widgetBtn.innerHTML = '<i class="fas fa-bell mr-2"></i> Enable Notifications';
            widgetBtn.classList.remove('bg-gray-500', 'hover:bg-gray-600');
            widgetBtn.classList.add('bg-funaab-green-600', 'hover:bg-funaab-green-700');
        }
    }
}

function subscribeUser() {
    const applicationServerKey = urlB64ToUint8Array(applicationServerPublicKey);
    
    swRegistration.pushManager.subscribe({
        userVisibleOnly: true,
        applicationServerKey: applicationServerKey
    })
    .then(function(subscription) {
        console.log('User is subscribed:', subscription);
        
        // Send subscription to server
        fetch('/api/subscribe', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(subscription)
        })
        .then(function(response) {
            if (response.ok) {
                isSubscribed = true;
                updateUI();
                showWelcomeNotification();
            }
        });
    })
    .catch(function(err) {
        console.log('Failed to subscribe user: ', err);
    });
}

function unsubscribeUser() {
    swRegistration.pushManager.getSubscription()
    .then(function(subscription) {
        if (subscription) {
            return subscription.unsubscribe();
        }
    })
    .then(function() {
        return fetch('/api/unsubscribe', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
    })
    .then(function() {
        isSubscribed = false;
        updateUI();
        console.log('User is unsubscribed');
    })
    .catch(function(err) {
        console.log('Error unsubscribing', err);
    });
}

function showWelcomeNotification() {
    // Send welcome notification
    fetch('/api/send-welcome', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
    });
}

function initializePushNotifications() {
    if ('serviceWorker' in navigator && 'PushManager' in window) {
        console.log('Service Worker and Push are supported');
        
        navigator.serviceWorker.register('/static/sw.js')
        .then(function(swReg) {
            console.log('Service Worker registered', swReg);
            swRegistration = swReg;
            
            return swRegistration.pushManager.getSubscription();
        })
        .then(function(subscription) {
            isSubscribed = !(subscription === null);
            updateUI();
            
            const subscribeBtn = document.getElementById('enableNotifications');
            const widgetBtn = document.getElementById('enableNotificationsWidget');
            
            if (subscribeBtn) {
                subscribeBtn.addEventListener('click', function() {
                    if (isSubscribed) {
                        unsubscribeUser();
                    } else {
                        subscribeUser();
                    }
                });
            }
            
            if (widgetBtn) {
                widgetBtn.addEventListener('click', function() {
                    if (isSubscribed) {
                        unsubscribeUser();
                    } else {
                        subscribeUser();
                    }
                });
            }
        });
    } else {
        console.warn('Service Worker or Push is not supported');
        const widgetBtn = document.getElementById('enableNotificationsWidget');
        if (widgetBtn) {
            widgetBtn.style.opacity = '0.5';
            widgetBtn.style.cursor = 'not-allowed';
            widgetBtn.title = 'Push notifications not supported on this browser';
        }
    }
}

// Auto-initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initializePushNotifications();
});