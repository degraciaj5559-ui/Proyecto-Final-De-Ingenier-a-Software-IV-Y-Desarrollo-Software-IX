// Service Worker mínimo: habilita que el navegador ofrezca "Instalar app"
// (PWA) y cachea el shell estático básico para que la interfaz cargue
// más rápido. No intenta cachear contenido dinámico (cursos, tareas,
// mensajes) para evitar mostrar datos desactualizados.
const CACHE_NAME = 'nexoacademico-shell-v1';
const SHELL_URLS = [
  '/static/manifest.json',
  '/static/icons/icon-192.png',
  '/static/icons/icon-512.png',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(SHELL_URLS)).catch(() => {})
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (event) => {
  // Solo intercepta assets estáticos propios del shell; todo lo demás
  // (páginas, formularios, media) va directo a la red como siempre.
  if (event.request.method !== 'GET' || !SHELL_URLS.some((u) => event.request.url.endsWith(u))) {
    return;
  }
  event.respondWith(
    caches.match(event.request).then((cached) => cached || fetch(event.request))
  );
});
