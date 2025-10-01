function formatSats(sats) {
    return new Intl.NumberFormat('en-US').format(Math.floor(sats));
}

function formatDate(dateString) {
    return new Date(dateString).toLocaleString();
}

function showError(message) {
    alert(message);
}

function showSuccess(message) {
    alert(message);
}
