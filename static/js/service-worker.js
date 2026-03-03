/**
 * 🚀 Service Worker pour FuckNRoses PWA
 * Cache les ressources pour un fonctionnement offline
 */

const CACHE_NAME = 'fucknroses-v1';
const RUNTIME_CACHE = 'fucknroses-runtime-v1';

// Ressources à mettre en cache immédiatement
const PRECACHE_URLS = [
    '/',
    '/static/css/header-fnr.css',
    '/static/css/unicorn-base.css',
    '/static/images/logo.png',
    '/static/images/apple-touch-icon.png',
];

// Installation du Service Worker
self.addEventListener('install', (event) => {
    console.log('[Service Worker] Installation...');
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => {
                console.log('[Service Worker] Mise en cache des ressources');
                return cache.addAll(PRECACHE_URLS);
            })
            .then(() => self.skipWaiting())
    );
});

// Activation du Service Worker
self.addEventListener('activate', (event) => {
    console.log('[Service Worker] Activation...');
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames
                    .filter((cacheName) => {
                        return cacheName !== CACHE_NAME && cacheName !== RUNTIME_CACHE;
                    })
                    .map((cacheName) => {
                        console.log('[Service Worker] Suppression du cache:', cacheName);
                        return caches.delete(cacheName);
                    })
            );
        })
        .then(() => self.clients.claim())
    );
});

// Stratégie: Network First, puis Cache
self.addEventListener('fetch', (event) => {
    // Ignorer les requêtes non-GET
    if (event.request.method !== 'GET') {
        return;
    }

    // Ignorer les requêtes vers l'API Django (toujours en ligne)
    if (event.request.url.includes('/api/') || 
        event.request.url.includes('/admin/') ||
        event.request.url.includes('/accounts/')) {
        return;
    }

    event.respondWith(
        fetch(event.request)
            .then((response) => {
                // Si la requête réussit, mettre en cache et retourner
                if (response && response.status === 200) {
                    const responseToCache = response.clone();
                    caches.open(RUNTIME_CACHE).then((cache) => {
                        // Ne mettre en cache que les ressources statiques
                        if (event.request.url.includes('/static/') || 
                            event.request.url.includes('/media/')) {
                            cache.put(event.request, responseToCache);
                        }
                    });
                }
                return response;
            })
            .catch(() => {
                // Si la requête échoue, chercher dans le cache
                return caches.match(event.request).then((response) => {
                    if (response) {
                        return response;
                    }
                    // Si pas dans le cache, retourner une page offline basique
                    if (event.request.destination === 'document') {
                        return caches.match('/');
                    }
                });
            })
    );
});

// Gestion des messages depuis le client
self.addEventListener('message', (event) => {
    if (event.data && event.data.type === 'SKIP_WAITING') {
        self.skipWaiting();
    }
});

