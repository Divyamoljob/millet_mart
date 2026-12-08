/**
 * Millet Mart - Main Client-side Script
 */

document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('input[data-numeric-only="true"]').forEach(input => {
        input.addEventListener('input', function () {
            this.value = this.value.replace(/[^0-9]/g, '').slice(0, 10);
        });
    });

    // 1. Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) {
                bsAlert.close();
            }
        }, 5000);
    });

    // 2. Quantity selector +/- buttons for product cards and details
    document.querySelectorAll('.btn-qty-minus').forEach(btn => {
        btn.addEventListener('click', function () {
            const input = this.closest('.qty-input-group').querySelector('.qty-field');
            if (input) {
                let val = parseInt(input.value) || 1;
                if (val > 1) {
                    input.value = val - 1;
                }
            }
        });
    });

    document.querySelectorAll('.btn-qty-plus').forEach(btn => {
        btn.addEventListener('click', function () {
            const input = this.closest('.qty-input-group').querySelector('.qty-field');
            if (input) {
                let val = parseInt(input.value) || 1;
                let max = parseInt(input.getAttribute('max')) || 99;
                if (val < max) {
                    input.value = val + 1;
                }
            }
        });
    });

    // 3. Payment Method Switcher (reveals extra input fields for UPI / Card)
    const paymentMethods = document.querySelectorAll('input[name="payment_method"]');
    const upiFields = document.getElementById('upi-fields');
    const cardFields = document.getElementById('card-fields');
    const codNote = document.getElementById('cod-note');

    function togglePaymentFields(method) {
        if (!upiFields || !cardFields || !codNote) return;

        upiFields.style.display = 'none';
        cardFields.style.display = 'none';
        codNote.style.display = 'none';

        if (method === 'UPI') {
            upiFields.style.display = 'block';
            const upiInput = upiFields.querySelector('input');
            if (upiInput) upiInput.required = true;
            if (cardFields.querySelector('input')) cardFields.querySelector('input').required = false;
        } else if (method === 'Credit/Debit Card') {
            cardFields.style.display = 'block';
            cardFields.querySelectorAll('input').forEach(inp => inp.required = true);
            if (upiFields.querySelector('input')) upiFields.querySelector('input').required = false;
        } else if (method === 'Cash on Delivery') {
            codNote.style.display = 'block';
            if (upiFields.querySelector('input')) upiFields.querySelector('input').required = false;
            cardFields.querySelectorAll('input').forEach(inp => inp.required = false);
        }
    }

    paymentMethods.forEach(radio => {
        radio.addEventListener('change', function () {
            togglePaymentFields(this.value);
        });
        if (radio.checked) {
            togglePaymentFields(radio.value);
        }
    });

    // 4. Admin Image Preview
    const imageInput = document.querySelector('input[type="file"][name="image"]');
    const previewContainer = document.getElementById('image-preview');
    if (imageInput && previewContainer) {
        imageInput.addEventListener('change', function (e) {
            const file = e.target.files[0];
            if (file) {
                const reader = new FileReader();
                reader.onload = function (evt) {
                    previewContainer.src = evt.target.result;
                    previewContainer.style.display = 'block';
                }
                reader.readAsDataURL(file);
            }
        });
    }
});
