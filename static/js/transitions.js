/**
 * Page Transitions & Smooth Scrolling
 */
document.addEventListener('DOMContentLoaded', function() {
    // Fade in main content
    const mainContent = document.querySelector('main');
    if (mainContent) {
        mainContent.style.opacity = '0';
        mainContent.style.transition = 'opacity 0.5s ease';
        setTimeout(function() {
            mainContent.style.opacity = '1';
        }, 150);
    }
    
    // Smooth scroll for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(function(anchor) {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            
            const target = document.querySelector(targetId);
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    // Add fade-in class to all cards with delay
    const cards = document.querySelectorAll('.movie-card, .stat-card, .similar-card');
    cards.forEach(function(card, index) {
        const delay = (index % 8) + 1;
        card.classList.add('fade-in');
        card.classList.add('fade-in-delay-' + delay);
    });
});