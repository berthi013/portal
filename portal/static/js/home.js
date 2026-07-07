/**
 * home.js
 * Efek khusus halaman utama Gudang Bersama KM 11.
 *
 * Fitur:
 * - Menjalankan video background sinematik secara aman.
 * - Menggunakan gambar poster jika video gagal, koneksi hemat data,
 *   atau pengguna mengaktifkan reduce motion.
 * - Pause video saat tab tidak aktif untuk menghemat perangkat.
 * - Efek parallax halus pada hero tanpa mengganggu keterbacaan.
 * - Animasi reveal ketika bagian halaman masuk viewport.
 * - Header berubah saat halaman di-scroll.
 * - Smooth scroll untuk tautan internal.
 * - Tombol play/pause opsional untuk aksesibilitas.
 */

(() => {
  'use strict';

  const SELECTORS = {
    page: '[data-cinematic-page]',
    video: '[data-cinematic-video]',
    videoToggle: '[data-video-toggle]',
    parallax: '[data-parallax]',
    reveal: '[data-reveal]',
    header: '.site-header',
    internalLink: 'a[href^="#"]'
  };

  const CLASSES = {
    jsReady: 'js-ready',
    videoLoading: 'cinematic-video-loading',
    videoReady: 'cinematic-video-ready',
    videoFallback: 'cinematic-video-fallback',
    videoPaused: 'cinematic-video-paused',
    headerScrolled: 'is-scrolled',
    revealVisible: 'is-visible'
  };

  const root = document.documentElement;
  const page = document.querySelector(SELECTORS.page);
  const video = document.querySelector(SELECTORS.video);
  const videoToggle = document.querySelector(SELECTORS.videoToggle);
  const header = document.querySelector(SELECTORS.header);

  const reducedMotionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  const coarsePointerQuery = window.matchMedia('(pointer: coarse)');
  const connection = navigator.connection || navigator.mozConnection || navigator.webkitConnection;

  let prefersReducedMotion = reducedMotionQuery.matches;
  let videoAllowed = true;
  let videoStarted = false;
  let userPausedVideo = false;
  let scrollFrame = null;
  let pointerFrame = null;

  root.classList.add(CLASSES.jsReady);

  /**
   * Menentukan apakah video sebaiknya dijalankan.
   * Pada mode hemat data atau koneksi sangat lambat, poster digunakan agar
   * landing page tetap cepat dibuka.
   */
  const canUseBackgroundVideo = () => {
    if (!video) return false;
    if (prefersReducedMotion) return false;

    if (connection?.saveData) return false;

    const effectiveType = String(connection?.effectiveType || '').toLowerCase();
    if (effectiveType === 'slow-2g' || effectiveType === '2g') return false;

    return true;
  };

  const setVideoState = (state) => {
    if (!page) return;

    page.classList.remove(
      CLASSES.videoLoading,
      CLASSES.videoReady,
      CLASSES.videoFallback,
      CLASSES.videoPaused
    );

    if (state) page.classList.add(state);
  };

  const updateVideoToggle = () => {
    if (!videoToggle || !video) return;

    const isPaused = video.paused;
    videoToggle.setAttribute('aria-pressed', String(!isPaused));
    videoToggle.setAttribute(
      'aria-label',
      isPaused ? 'Putar background video' : 'Jeda background video'
    );

    const icon = videoToggle.querySelector('[data-video-toggle-icon]');
    const label = videoToggle.querySelector('[data-video-toggle-label]');

    if (icon) icon.textContent = isPaused ? '▶' : 'Ⅱ';
    if (label) label.textContent = isPaused ? 'Putar' : 'Jeda';
  };

  const usePosterFallback = () => {
    videoAllowed = false;
    videoStarted = false;

    if (video) {
      video.pause();
      video.removeAttribute('autoplay');
      video.setAttribute('aria-hidden', 'true');
    }

    setVideoState(CLASSES.videoFallback);
    updateVideoToggle();
  };

  const startBackgroundVideo = async () => {
    if (!video || !canUseBackgroundVideo()) {
      usePosterFallback();
      return;
    }

    videoAllowed = true;
    setVideoState(CLASSES.videoLoading);

    // Persyaratan utama autoplay pada browser modern.
    video.muted = true;
    video.defaultMuted = true;
    video.loop = true;
    video.playsInline = true;
    video.setAttribute('muted', '');
    video.setAttribute('playsinline', '');
    video.setAttribute('aria-hidden', 'true');

    try {
      await video.play();
      videoStarted = true;
      setVideoState(CLASSES.videoReady);
      updateVideoToggle();
    } catch (error) {
      // Autoplay dapat diblokir oleh browser. Poster tetap ditampilkan.
      console.info('Background video tidak dapat diputar otomatis.', error);
      usePosterFallback();
    }
  };

  const bindVideoEvents = () => {
    if (!video) return;

    video.addEventListener('loadeddata', () => {
      if (!video.paused && videoAllowed) {
        videoStarted = true;
        setVideoState(CLASSES.videoReady);
      }
    });

    video.addEventListener('playing', () => {
      videoStarted = true;
      if (!userPausedVideo) setVideoState(CLASSES.videoReady);
      updateVideoToggle();
    });

    video.addEventListener('pause', () => {
      if (userPausedVideo) setVideoState(CLASSES.videoPaused);
      updateVideoToggle();
    });

    video.addEventListener('error', () => {
      usePosterFallback();
    });

    video.addEventListener('stalled', () => {
      if (!videoStarted) usePosterFallback();
    });

    if (videoToggle) {
      videoToggle.addEventListener('click', async () => {
        if (!videoAllowed && !canUseBackgroundVideo()) return;

        if (video.paused) {
          userPausedVideo = false;
          try {
            await video.play();
            setVideoState(CLASSES.videoReady);
          } catch (error) {
            console.info('Background video belum dapat diputar.', error);
            usePosterFallback();
          }
        } else {
          userPausedVideo = true;
          video.pause();
          setVideoState(CLASSES.videoPaused);
        }

        updateVideoToggle();
      });
    }
  };

  /**
   * Video dihentikan saat tab tidak terlihat agar CPU/GPU tidak bekerja
   * tanpa kebutuhan. Saat kembali, video diteruskan jika sebelumnya tidak
   * dijeda manual oleh pengguna.
   */
  const bindPageVisibility = () => {
    if (!video) return;

    document.addEventListener('visibilitychange', async () => {
      if (document.hidden) {
        if (!video.paused) video.pause();
        return;
      }

      if (videoAllowed && !userPausedVideo && canUseBackgroundVideo()) {
        try {
          await video.play();
          setVideoState(CLASSES.videoReady);
        } catch (error) {
          console.info('Background video tidak dapat dilanjutkan.', error);
        }
      }
    });
  };

  /**
   * Mengirim nilai scroll ke CSS melalui custom properties.
   * CSS dapat memakai nilai ini untuk gerak kamera sinematik yang sangat halus.
   */
  const updateScrollEffects = () => {
    scrollFrame = null;

    const scrollTop = window.scrollY || document.documentElement.scrollTop || 0;
    const scrollable = Math.max(
      document.documentElement.scrollHeight - window.innerHeight,
      1
    );
    const progress = Math.min(Math.max(scrollTop / scrollable, 0), 1);

    root.style.setProperty('--page-scroll', progress.toFixed(4));
    root.style.setProperty('--cinematic-shift-y', `${Math.min(scrollTop * 0.055, 42).toFixed(2)}px`);
    root.style.setProperty('--cinematic-scale', (1.035 + progress * 0.035).toFixed(4));

    if (header) {
      header.classList.toggle(CLASSES.headerScrolled, scrollTop > 28);
    }
  };

  const requestScrollUpdate = () => {
    if (scrollFrame !== null) return;
    scrollFrame = window.requestAnimationFrame(updateScrollEffects);
  };

  /**
   * Parallax hanya aktif pada desktop, pointer presisi, dan ketika pengguna
   * tidak meminta pengurangan animasi.
   */
  const bindPointerParallax = () => {
    if (!page || prefersReducedMotion || coarsePointerQuery.matches) return;

    const parallaxElements = [...document.querySelectorAll(SELECTORS.parallax)];
    if (!parallaxElements.length) return;

    page.addEventListener('pointermove', (event) => {
      if (pointerFrame !== null) window.cancelAnimationFrame(pointerFrame);

      pointerFrame = window.requestAnimationFrame(() => {
        const x = event.clientX / Math.max(window.innerWidth, 1) - 0.5;
        const y = event.clientY / Math.max(window.innerHeight, 1) - 0.5;

        root.style.setProperty('--pointer-x', x.toFixed(4));
        root.style.setProperty('--pointer-y', y.toFixed(4));

        parallaxElements.forEach((element) => {
          const strength = Number.parseFloat(element.dataset.parallax || '12');
          const safeStrength = Number.isFinite(strength) ? strength : 12;

          element.style.setProperty('--parallax-x', `${(x * safeStrength).toFixed(2)}px`);
          element.style.setProperty('--parallax-y', `${(y * safeStrength).toFixed(2)}px`);
        });

        pointerFrame = null;
      });
    });

    page.addEventListener('pointerleave', () => {
      root.style.setProperty('--pointer-x', '0');
      root.style.setProperty('--pointer-y', '0');

      parallaxElements.forEach((element) => {
        element.style.setProperty('--parallax-x', '0px');
        element.style.setProperty('--parallax-y', '0px');
      });
    });
  };

  /**
   * Section dan card tampil secara bertahap ketika masuk ke layar.
   */
  const bindRevealAnimations = () => {
    const items = [...document.querySelectorAll(SELECTORS.reveal)];
    if (!items.length) return;

    if (prefersReducedMotion || !('IntersectionObserver' in window)) {
      items.forEach((item) => item.classList.add(CLASSES.revealVisible));
      return;
    }

    const observer = new IntersectionObserver(
      (entries, currentObserver) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;

          entry.target.classList.add(CLASSES.revealVisible);
          currentObserver.unobserve(entry.target);
        });
      },
      {
        root: null,
        threshold: 0.12,
        rootMargin: '0px 0px -8% 0px'
      }
    );

    items.forEach((item, index) => {
      item.style.setProperty('--reveal-order', String(index % 8));
      observer.observe(item);
    });
  };

  const bindSmoothScroll = () => {
    document.querySelectorAll(SELECTORS.internalLink).forEach((link) => {
      link.addEventListener('click', (event) => {
        const targetId = link.getAttribute('href');
        if (!targetId || targetId === '#') return;

        let target;
        try {
          target = document.querySelector(targetId);
        } catch (error) {
          return;
        }

        if (!target) return;

        event.preventDefault();
        target.scrollIntoView({
          behavior: prefersReducedMotion ? 'auto' : 'smooth',
          block: 'start'
        });

        if (history.pushState) history.pushState(null, '', targetId);
      });
    });
  };

  const handleMotionPreferenceChange = (event) => {
    prefersReducedMotion = event.matches;

    if (prefersReducedMotion) {
      usePosterFallback();
      document.querySelectorAll(SELECTORS.reveal).forEach((item) => {
        item.classList.add(CLASSES.revealVisible);
      });
    } else if (!userPausedVideo) {
      startBackgroundVideo();
    }
  };

  const init = () => {
    if (!page) return;

    bindVideoEvents();
    bindPageVisibility();
    bindPointerParallax();
    bindRevealAnimations();
    bindSmoothScroll();

    window.addEventListener('scroll', requestScrollUpdate, { passive: true });
    window.addEventListener('resize', requestScrollUpdate, { passive: true });

    if (typeof reducedMotionQuery.addEventListener === 'function') {
      reducedMotionQuery.addEventListener('change', handleMotionPreferenceChange);
    } else if (typeof reducedMotionQuery.addListener === 'function') {
      reducedMotionQuery.addListener(handleMotionPreferenceChange);
    }

    updateScrollEffects();
    startBackgroundVideo();
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();
