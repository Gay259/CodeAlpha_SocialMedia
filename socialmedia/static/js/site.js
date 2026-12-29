document.querySelectorAll('[data-character-count]').forEach((field) => {
    const counter = document.querySelector(field.dataset.characterCount);
    if (!counter) {
        return;
    }

    const updateCount = () => {
        counter.textContent = `${field.value.length} characters`;
    };

    field.addEventListener('input', updateCount);
    updateCount();
});
