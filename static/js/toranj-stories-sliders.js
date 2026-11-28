/* Toranj Language Academy — Interactive Stories Viewer & Department Sliders */
(function () {
    'use strict';

    /* =========================================================================
       1. DEPARTMENT AUTOMATIC IMAGE SLIDERS (Crossfade, Hover Pause, Swipe)
       ========================================================================= */
    function initDepartmentSliders() {
        const sliders = document.querySelectorAll('[data-trj-slider]');
        const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

        sliders.forEach((slider) => {
            if (slider.dataset.trjSliderInit === '1') return;
            slider.dataset.trjSliderInit = '1';

            const slides = Array.from(slider.querySelectorAll('.trj-dept-slide'));
            const dots = Array.from(slider.querySelectorAll('.trj-slider-dot'));
            const prevBtn = slider.querySelector('[data-slider-prev]');
            const nextBtn = slider.querySelector('[data-slider-next]');
            const intervalMs = Math.max(2000, parseInt(slider.dataset.interval || '4500', 10));

            if (slides.length <= 1) return;

            let current = 0;
            let timer = null;
            let isPaused = false;
            let touchStartX = 0;

            function goTo(index) {
                current = (index + slides.length) % slides.length;
                slides.forEach((el, idx) => {
                    const isActive = idx === current;
                    el.classList.toggle('active', isActive);
                    el.setAttribute('aria-hidden', isActive ? 'false' : 'true');
                });
                dots.forEach((dot, idx) => {
                    dot.classList.toggle('active', idx === current);
                    dot.setAttribute('aria-selected', idx === current ? 'true' : 'false');
                });
            }

            function startAuto() {
                if (reducedMotion || isPaused) return;
                stopAuto();
                timer = window.setInterval(() => goTo(current + 1), intervalMs);
            }

            function stopAuto() {
                if (timer) {
                    window.clearInterval(timer);
                    timer = null;
                }
            }

            if (prevBtn) {
                prevBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    goTo(current - 1);
                    startAuto();
                });
            }
            if (nextBtn) {
                nextBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    goTo(current + 1);
                    startAuto();
                });
            }

            dots.forEach((dot, idx) => {
                dot.addEventListener('click', (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    goTo(idx);
                    startAuto();
                });
            });

            slider.addEventListener('mouseenter', () => {
                isPaused = true;
                stopAuto();
            });
            slider.addEventListener('mouseleave', () => {
                isPaused = false;
                startAuto();
            });

            slider.addEventListener('touchstart', (e) => {
                touchStartX = e.changedTouches[0].clientX;
                stopAuto();
            }, { passive: true });

            slider.addEventListener('touchend', (e) => {
                const dx = e.changedTouches[0].clientX - touchStartX;
                if (Math.abs(dx) > 40) {
                    goTo(dx > 0 ? current - 1 : current + 1);
                }
                startAuto();
            }, { passive: true });

            startAuto();
        });
    }

    /* =========================================================================
       2. INSTAGRAM-STYLE FULL-SCREEN STORY VIEWER
       ========================================================================= */
    const StoryViewer = {
        data: {},
        deptOrder: ['english', 'german', 'french', 'turkish'],
        activeDept: null,
        activeIndex: 0,
        isOpen: false,
        isPaused: false,
        rafId: null,
        durationMs: 5000,
        elapsedMs: 0,
        lastTick: 0,
        videoEl: null,
        touchStartX: 0,
        touchStartY: 0,
        holdTimer: null,
        wasHeld: false,

        init() {
            const jsonEl = document.getElementById('toranj-stories-data');
            if (jsonEl) {
                try {
                    this.data = JSON.parse(jsonEl.textContent || '{}');
                } catch (err) {
                    this.data = {};
                }
            }

            this.modal = document.getElementById('trj-story-modal');
            if (!this.modal) return;

            this.progressWrap = document.getElementById('trj-story-progress');
            this.mediaBox = document.getElementById('trj-story-media');
            this.deptTitleEl = document.getElementById('trj-story-dept-title');
            this.deptAvatarEl = document.getElementById('trj-story-dept-avatar');
            this.titleEl = document.getElementById('trj-story-title');
            this.descEl = document.getElementById('trj-story-desc');
            this.ctaEl = document.getElementById('trj-story-cta');
            this.stageEl = document.getElementById('trj-story-stage');

            document.querySelectorAll('[data-open-story-dept]').forEach((btn) => {
                btn.addEventListener('click', () => {
                    const dept = btn.getAttribute('data-open-story-dept');
                    this.openDepartment(dept, 0);
                });
            });

            const closeBtn = document.getElementById('trj-story-close');
            const prevBtn = document.getElementById('trj-story-prev');
            const nextBtn = document.getElementById('trj-story-next');

            if (closeBtn) closeBtn.addEventListener('click', () => this.close());
            if (prevBtn) prevBtn.addEventListener('click', (e) => { e.stopPropagation(); this.prev(); });
            if (nextBtn) nextBtn.addEventListener('click', (e) => { e.stopPropagation(); this.next(); });

            this.modal.addEventListener('click', (e) => {
                if (e.target === this.modal) this.close();
            });

            if (this.stageEl) {
                // Press & hold to pause, release to resume
                const onHoldStart = (e) => {
                    if (e.target.closest('a, button')) return;
                    this.wasHeld = false;
                    this.holdTimer = setTimeout(() => {
                        this.wasHeld = true;
                        this.pause();
                    }, 160);
                };
                const onHoldEnd = (e) => {
                    clearTimeout(this.holdTimer);
                    if (this.wasHeld) {
                        this.resume();
                        setTimeout(() => { this.wasHeld = false; }, 50);
                    }
                };

                this.stageEl.addEventListener('mousedown', onHoldStart);
                window.addEventListener('mouseup', onHoldEnd);

                this.stageEl.addEventListener('touchstart', (e) => {
                    if (e.target.closest('a, button')) return;
                    this.touchStartX = e.changedTouches[0].clientX;
                    this.touchStartY = e.changedTouches[0].clientY;
                    onHoldStart(e);
                }, { passive: true });

                this.stageEl.addEventListener('touchend', (e) => {
                    clearTimeout(this.holdTimer);
                    if (this.wasHeld) {
                        this.resume();
                        this.wasHeld = false;
                        return;
                    }
                    if (e.target.closest('a, button')) return;
                    const dx = e.changedTouches[0].clientX - this.touchStartX;
                    const dy = e.changedTouches[0].clientY - this.touchStartY;
                    if (dy > 90 && Math.abs(dy) > Math.abs(dx)) {
                        this.close();
                    } else if (Math.abs(dx) > 45) {
                        if (dx > 0) this.prev(); else this.next();
                    }
                }, { passive: true });

                // Tap left/right edges of stage to navigate
                this.stageEl.addEventListener('click', (e) => {
                    if (this.wasHeld || e.target.closest('a, button')) return;
                    const rect = this.stageEl.getBoundingClientRect();
                    const x = e.clientX - rect.left;
                    if (x < rect.width * 0.32) {
                        this.next();
                    } else if (x > rect.width * 0.68) {
                        this.prev();
                    }
                });
            }

            // Desktop keyboard navigation
            document.addEventListener('keydown', (e) => {
                if (!this.isOpen) return;
                if (e.key === 'Escape') this.close();
                else if (e.key === 'ArrowLeft') this.next();
                else if (e.key === 'ArrowRight') this.prev();
                else if (e.key === ' ') {
                    e.preventDefault();
                    this.isPaused ? this.resume() : this.pause();
                }
            });
        },

        openDepartment(dept, index) {
            const list = this.data[dept];
            if (!list || !list.length) return;
            this.activeDept = dept;
            this.activeIndex = index || 0;
            this.isOpen = true;
            this.isPaused = false;
            this.modal.classList.add('open');
            this.modal.classList.remove('paused');
            document.body.style.overflow = 'hidden';
            this.renderCurrent();
        },

        previewSingle(storyObj) {
            this.data['__preview__'] = [storyObj];
            this.openDepartment('__preview__', 0);
        },

        close() {
            this.stopLoop();
            if (this.videoEl) {
                try { this.videoEl.pause(); } catch (e) {}
                this.videoEl = null;
            }
            this.isOpen = false;
            this.isPaused = false;
            this.modal.classList.remove('open', 'paused');
            document.body.style.overflow = '';
        },

        pause() {
            if (!this.isOpen || this.isPaused) return;
            this.isPaused = true;
            this.modal.classList.add('paused');
            if (this.videoEl) {
                try { this.videoEl.pause(); } catch (e) {}
            }
        },

        resume() {
            if (!this.isOpen || !this.isPaused) return;
            this.isPaused = false;
            this.modal.classList.remove('paused');
            this.lastTick = performance.now();
            if (this.videoEl) {
                try { this.videoEl.play(); } catch (e) {}
            }
        },

        next() {
            const list = this.data[this.activeDept] || [];
            if (this.activeIndex + 1 < list.length) {
                this.activeIndex += 1;
                this.renderCurrent();
                return;
            }
            // Move to next department that has stories
            const curPos = this.deptOrder.indexOf(this.activeDept);
            if (curPos !== -1) {
                for (let i = curPos + 1; i < this.deptOrder.length; i++) {
                    const nextDept = this.deptOrder[i];
                    if (this.data[nextDept] && this.data[nextDept].length) {
                        this.activeDept = nextDept;
                        this.activeIndex = 0;
                        this.renderCurrent();
                        return;
                    }
                }
            }
            this.close();
        },

        prev() {
            if (this.activeIndex > 0) {
                this.activeIndex -= 1;
                this.renderCurrent();
                return;
            }
            const curPos = this.deptOrder.indexOf(this.activeDept);
            if (curPos > 0) {
                for (let i = curPos - 1; i >= 0; i--) {
                    const prevDept = this.deptOrder[i];
                    if (this.data[prevDept] && this.data[prevDept].length) {
                        this.activeDept = prevDept;
                        this.activeIndex = this.data[prevDept].length - 1;
                        this.renderCurrent();
                        return;
                    }
                }
            }
            this.elapsedMs = 0;
        },

        stopLoop() {
            if (this.rafId) {
                cancelAnimationFrame(this.rafId);
                this.rafId = null;
            }
        },

        renderCurrent() {
            this.stopLoop();
            if (this.videoEl) {
                try { this.videoEl.pause(); } catch (e) {}
                this.videoEl = null;
            }

            const list = this.data[this.activeDept] || [];
            const item = list[this.activeIndex];
            if (!item) {
                this.close();
                return;
            }

            // Mark department ring as viewed
            const triggerRing = document.querySelector('[data-open-story-dept="' + this.activeDept + '"] .trj-story-ring');
            if (triggerRing) triggerRing.classList.add('trj-ring-viewed');

            // Build top progress tracks
            this.progressWrap.innerHTML = '';
            list.forEach((_, idx) => {
                const track = document.createElement('div');
                track.className = 'trj-story-progress-track';
                const fill = document.createElement('div');
                fill.className = 'trj-story-progress-fill';
                fill.style.width = idx < this.activeIndex ? '100%' : '0%';
                track.appendChild(fill);
                this.progressWrap.appendChild(track);
            });

            this.deptTitleEl.textContent = item.dept_label || '';
            if (this.deptAvatarEl && item.cover_url) {
                this.deptAvatarEl.src = item.cover_url;
            }

            this.titleEl.textContent = item.title || '';
            this.titleEl.style.display = item.title ? 'block' : 'none';
            this.descEl.textContent = item.description || '';
            this.descEl.style.display = item.description ? 'block' : 'none';

            if (item.cta_url && item.cta_text) {
                this.ctaEl.href = item.cta_url;
                this.ctaEl.textContent = item.cta_text;
                this.ctaEl.style.display = 'inline-flex';
            } else {
                this.ctaEl.style.display = 'none';
            }

            // Render image or video
            this.mediaBox.innerHTML = '';
            this.elapsedMs = 0;
            this.durationMs = Math.max(2000, (item.duration_seconds || 5) * 1000);

            if (item.media_type === 'video') {
                const vid = document.createElement('video');
                vid.src = item.media_url;
                vid.playsInline = true;
                vid.autoplay = true;
                vid.muted = false;
                vid.setAttribute('playsinline', '');
                vid.addEventListener('loadedmetadata', () => {
                    if (vid.duration && isFinite(vid.duration) && vid.duration > 0.5) {
                        this.durationMs = vid.duration * 1000;
                    }
                });
                vid.addEventListener('ended', () => this.next());
                vid.play().catch(() => {
                    vid.muted = true;
                    vid.play().catch(() => {});
                });
                this.videoEl = vid;
                this.mediaBox.appendChild(vid);
            } else {
                const img = document.createElement('img');
                img.src = item.media_url;
                img.alt = item.title || item.dept_label || 'Toranj Story';
                this.mediaBox.appendChild(img);
            }

            this.lastTick = performance.now();
            this.startLoop();
        },

        startLoop() {
            const fills = this.progressWrap.querySelectorAll('.trj-story-progress-fill');
            const activeFill = fills[this.activeIndex];

            const tick = (now) => {
                if (!this.isOpen) return;
                if (!this.isPaused) {
                    if (this.videoEl && this.videoEl.duration && isFinite(this.videoEl.duration)) {
                        const pct = Math.min(100, (this.videoEl.currentTime / this.videoEl.duration) * 100);
                        if (activeFill) activeFill.style.width = pct + '%';
                    } else {
                        const dt = now - this.lastTick;
                        this.elapsedMs += dt;
                        const pct = Math.min(100, (this.elapsedMs / this.durationMs) * 100);
                        if (activeFill) activeFill.style.width = pct + '%';
                        if (this.elapsedMs >= this.durationMs) {
                            this.next();
                            return;
                        }
                    }
                }
                this.lastTick = now;
                this.rafId = requestAnimationFrame(tick);
            };
            this.rafId = requestAnimationFrame(tick);
        }
    };

    window.ToranjStoryViewer = StoryViewer;
    window.ToranjInitSliders = initDepartmentSliders;

    document.addEventListener('DOMContentLoaded', function () {
        initDepartmentSliders();
        StoryViewer.init();
    });
})();
