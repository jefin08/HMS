/**
 * HMS Frontend Logic
 * Handles UI interactions, animations, and page navigation.
 */

document.addEventListener('DOMContentLoaded', () => {

    // 1. Preloader Logic
    const loader = document.getElementById('loader');
    if (loader) {
        // Simulate a brief loading state for smooth UX
        setTimeout(() => {
            loader.style.opacity = '0';
            setTimeout(() => {
                loader.style.display = 'none';
            }, 500);
        }, 500);
    }

    // 2. Global Form Handling (Mock Redirects) - REMOVED for Backend Integration
    // document.addEventListener('submit', (e) => {
    //    ... logic removed to allow Django forms to work ...
    // });

    // 3. Navbar Scrolled State
    const navbar = document.querySelector('.navbar');
    if (navbar) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled', 'shadow-sm');
            } else {
                navbar.classList.remove('scrolled', 'shadow-sm');
            }
        });
    }

    // 4. Input Animations (Floating Labels if used)
    const formInputs = document.querySelectorAll('.form-control');
    formInputs.forEach(input => {
        input.parentElement.classList.add('transition-all'); // Ensure parent has transition class if needed
        input.addEventListener('focus', () => {
            input.parentElement.classList.add('focused');
        });
        input.addEventListener('blur', () => {
            if (input.value === '') {
                input.parentElement.classList.remove('focused');
            }
        });
    });

});

// Alpine.js is still included in head for basic x-data toggles if needed,
// but we are no longer using the global store.
