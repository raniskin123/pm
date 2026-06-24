// JS используется только для слайдера, как в ТЗ.
// МЕНЯТЬ ТУТ: если нужно другое время автопереключения, измени SLIDE_DELAY.
const SLIDE_DELAY = 3000;

document.addEventListener('DOMContentLoaded', () => {
    const slider = document.querySelector('[data-slider]');
    if (!slider) return;

    const slides = Array.from(slider.querySelectorAll('.slider-slide'));
    const prevButton = slider.querySelector('[data-slider-prev]');
    const nextButton = slider.querySelector('[data-slider-next]');
    let currentIndex = 0;
    let timerId = null;

    function showSlide(index) {
        slides.forEach((slide, slideIndex) => {
            slide.classList.toggle('active', slideIndex === index);
        });
        currentIndex = index;
    }

    function nextSlide() {
        const nextIndex = (currentIndex + 1) % slides.length;
        showSlide(nextIndex);
    }

    function prevSlide() {
        const prevIndex = (currentIndex - 1 + slides.length) % slides.length;
        showSlide(prevIndex);
    }

    function restartTimer() {
        if (timerId) clearInterval(timerId);
        timerId = setInterval(nextSlide, SLIDE_DELAY);
    }

    if (prevButton) {
        prevButton.addEventListener('click', () => {
            prevSlide();
            restartTimer();
        });
    }

    if (nextButton) {
        nextButton.addEventListener('click', () => {
            nextSlide();
            restartTimer();
        });
    }

    showSlide(0);
    restartTimer();
});
