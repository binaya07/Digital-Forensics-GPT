document.addEventListener('DOMContentLoaded', function() {
    var flashMessage = document.getElementById('flash-message');
    if (flashMessage) {
      setTimeout(function() {
        var alert = new bootstrap.Alert(flashMessage);
        alert.close();
      }, 5000); // 5000 milliseconds = 5 seconds
    }
  });