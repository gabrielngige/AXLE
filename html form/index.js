// manipulate the DOM to get the form data and save it to a file called data.json by listening to the submit event to the form and using the fs .
const fs = require('fs');

function submitForm() {
    const form = document.getElementById('contact-form');
    const formData = {
        firstName: formData.elements['first_name'].value,
        lastname: formData.elements['last_name'].value,
        email: formData.elements['email'].value,
        phone: formData.elements['phone'].value,
        gender: formData.elements['gender'].value,
        message: formData.elements['message'].value
    };

    fs.writeFile('data.json', JSON.stringify(formData, null, 2), (err) => {
        if (err) {
            console.error('Error writing to file:', err);
            alert('An error occured while saving your data. Please try again.');
        } else {
            alert('Form submitted successfully!');
            form.reset(); // Reset the form after submission
        }
    })
}