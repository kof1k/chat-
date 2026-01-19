document.addEventListener('DOMContentLoaded', function() {
    fetch('/api/theme/')
        .then(response => response.json())
        .then(data => {
            document.body.className = 'theme-' + data.theme;
            document.documentElement.style.setProperty('--text-color', data.text_color);
        })
        .catch(() => {});
    
    const inputs = document.querySelectorAll('.terminal-input');
    inputs.forEach(input => {
        input.addEventListener('focus', function() {
            this.parentElement.classList.add('focused');
        });
        input.addEventListener('blur', function() {
            this.parentElement.classList.remove('focused');
        });
    });
});
