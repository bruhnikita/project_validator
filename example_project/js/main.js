// Главный JavaScript файл
document.addEventListener('DOMContentLoaded', function() {
    console.log('Приложение загружено');
    
    const button = document.querySelector('.btn-primary');
    if (button) {
        button.addEventListener('click', function() {
            alert('Кнопка нажата!');
        });
    }
});