// Color picker functionality for Notification Banner admin
document.addEventListener('DOMContentLoaded', function() {
    const customColorField = document.querySelector('#id_custom_color_code');
    if (customColorField) {
        // Create color picker input
        const colorPickerWrapper = document.createElement('div');
        colorPickerWrapper.style.cssText = 'display: flex; align-items: center; gap: 10px; margin-top: 5px;';
        
        const colorPicker = document.createElement('input');
        colorPicker.type = 'color';
        colorPicker.id = 'color_picker_input';
        colorPicker.style.cssText = 'width: 60px; height: 40px; cursor: pointer; border: 1px solid #ccc; border-radius: 4px;';
        
        // Set initial color if field has value
        if (customColorField.value) {
            colorPicker.value = customColorField.value;
        } else {
            colorPicker.value = '#FFA500'; // Default red
        }
        
        // Sync color picker to text field
        colorPicker.addEventListener('input', function() {
            customColorField.value = this.value;
        });
        
        // Sync text field to color picker
        customColorField.addEventListener('input', function() {
            if (this.value.match(/^#[0-9A-Fa-f]{6}$/)) {
                colorPicker.value = this.value;
            }
        });
        
        // Create label
        const label = document.createElement('label');
        label.htmlFor = 'color_picker_input';
        label.textContent = 'Pick Color:';
        label.style.cssText = 'font-weight: normal; margin: 0;';
        
        // Create preview
        const preview = document.createElement('span');
        preview.id = 'color_preview';
        preview.style.cssText = 'display: inline-block; width: 40px; height: 30px; border: 1px solid #ccc; border-radius: 4px; background-color: ' + colorPicker.value + ';';
        
        // Update preview when color changes
        function updatePreview() {
            preview.style.backgroundColor = customColorField.value || colorPicker.value;
        }
        
        colorPicker.addEventListener('input', updatePreview);
        customColorField.addEventListener('input', updatePreview);
        
        // Insert elements
        colorPickerWrapper.appendChild(label);
        colorPickerWrapper.appendChild(colorPicker);
        colorPickerWrapper.appendChild(preview);
        customColorField.parentNode.appendChild(colorPickerWrapper);
        
        // Add help text
        const helpText = document.createElement('p');
        helpText.className = 'help';
        helpText.textContent = 'Click the color box to pick a color, or enter a hex code (e.g., #FF5733). If a custom color is provided, it will override the background color option above.';
        helpText.style.cssText = 'margin-top: 5px; color: #666; font-size: 12px;';
        colorPickerWrapper.parentNode.appendChild(helpText);
    }
});

