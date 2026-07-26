document.addEventListener('DOMContentLoaded', () => {
    // 1. Navbar Scroll Effect
    const navbar = document.querySelector('.navbar');
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });

    // 2. Intersection Observer for Micro-Animations
    const appearOptions = {
        threshold: 0.15,
        rootMargin: "0px 0px -50px 0px"
    };

    const appearOnScroll = new IntersectionObserver(function(entries, observer) {
        entries.forEach(entry => {
            if (!entry.isIntersecting) {
                return;
            } else {
                entry.target.classList.add('appear');
                observer.unobserve(entry.target);
            }
        });
    }, appearOptions);

    // Lấy tất cả các phần tử có animation classes
    const faders = document.querySelectorAll('.fade-in, .fade-in-up, .fade-in-left, .fade-in-scale, .slide-in-right');
    
    // Kích hoạt thủ công cho khu vực Hero ngay khi tải trang
    const heroElements = document.querySelectorAll('.hero-content.fade-in, .hero-image.slide-in-right');
    heroElements.forEach(el => {
        setTimeout(() => {
            el.classList.add('appear');
        }, 100);
    });

    // Quan sát các phần tử còn lại
    faders.forEach(fader => {
        if(!fader.classList.contains('hero-content') && !fader.classList.contains('hero-image')) {
            appearOnScroll.observe(fader);
        }
    });
});
