function validateForm() {
    const name = document.forms["surveyForm"]["name"].value
    const age = document.forms["surveyForm"]["age"].value
    const feedback = document.forms["surveyForm"]["feedback"].value

    if (name.trim() === "" || age === "" || feedback.trim() === "") {
        alert("All fields are required!")
        return false;
    }

    if (isNaN(age) || age < 0 || age > 120) {
        alert("Please enter a valid age.")
        return false;
    }
}