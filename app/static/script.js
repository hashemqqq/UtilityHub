
console.log("UtilityHub loaded successfully.");

document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("image-converter-form");

    if (!form) return;

    const dropzone = document.getElementById("image-dropzone");
    const fileInput = document.getElementById("image-file");
    const previewContainer = document.getElementById("image-preview-container");
    const preview = document.getElementById("image-preview");
    const fileName = document.getElementById("image-file-name");
    const fileSize = document.getElementById("image-file-size");
    const removeButton = document.getElementById("remove-image");

    const outputFormat = document.getElementById("output_format");
    const qualityContainer = document.getElementById("quality-container");

    const progressSection = document.getElementById("conversion-progress");
    const progressBar = document.getElementById("progress-bar");
    const progressText = document.getElementById("progress-text");

    const resultSection = document.getElementById("conversion-result");
    const resultFileName = document.getElementById("result-file-name");
    const resultFileSize = document.getElementById("result-file-size");
    const sizeDifference = document.getElementById("result-size-difference");

    const errorMessage = document.getElementById("conversion-error");
    const convertButton = document.getElementById("convert-button");

    let previewUrl = null;

    function formatBytes(bytes) {
        if (bytes < 1024) return `${bytes} B`;
        if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
        return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
    }

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.hidden = false;
    }

    function clearResult() {
        resultSection.hidden = true;
        errorMessage.hidden = true;
    }

    function createFileList(file) {
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);
        return dataTransfer.files;
    }

    function selectFile(file) {
        clearResult();

        if (!file) return;

        const allowedTypes = ["image/jpeg", "image/png", "image/webp"];

        if (!allowedTypes.includes(file.type)) {
            showError("Please select a JPG, PNG or WEBP image.");
            return;
        }

        if (file.size > 20 * 1024 * 1024) {
            showError("The maximum file size is 20 MB.");
            return;
        }

        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
        }

        previewUrl = URL.createObjectURL(file);
        preview.src = previewUrl;

        fileName.textContent = file.name;
        fileSize.textContent = `Original size: ${formatBytes(file.size)}`;

        document.getElementById("upload-prompt").hidden = true;
        previewContainer.hidden = false;

        fileInput.files = createFileList(file);
    }

    // Clicking the drop zone opens the file picker.
    dropzone.addEventListener("click", event => {
        if (event.target.closest("#remove-image")) return;
        fileInput.click();
    });

    dropzone.addEventListener("keydown", event => {
        if (event.key === "Enter" || event.key === " ") {
            event.preventDefault();
            fileInput.click();
        }
    });

    fileInput.addEventListener("change", () => {
        selectFile(fileInput.files[0]);
    });

    // Prevent the browser from opening files dropped anywhere on the page.
    document.addEventListener("dragover", event => {
        event.preventDefault();
    });

    document.addEventListener("drop", event => {
        event.preventDefault();
    });

    // Handle files dropped specifically inside our drop zone.
    dropzone.addEventListener("dragenter", event => {
        event.preventDefault();
        dropzone.classList.add("drag-over");
    });

    dropzone.addEventListener("dragover", event => {
        event.preventDefault();
        event.dataTransfer.dropEffect = "copy";
        dropzone.classList.add("drag-over");
    });

    dropzone.addEventListener("dragleave", event => {
        if (!dropzone.contains(event.relatedTarget)) {
            dropzone.classList.remove("drag-over");
        }
    });

    dropzone.addEventListener("drop", event => {
        event.preventDefault();
        event.stopPropagation();

        dropzone.classList.remove("drag-over");

        const file = event.dataTransfer.files[0];

        if (file) {
            selectFile(file);
        }
    });

    // Remove selected image.
    removeButton.addEventListener("click", event => {
        event.stopPropagation();

        fileInput.value = "";
        preview.src = "";

        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
            previewUrl = null;
        }

        previewContainer.hidden = true;
        document.getElementById("upload-prompt").hidden = false;

        clearResult();
    });

    // PNG does not use the quality setting.
    function updateQualityVisibility() {
        qualityContainer.hidden = outputFormat.value === "png";
    }

    outputFormat.addEventListener("change", updateQualityVisibility);
    updateQualityVisibility();

    // Conversion submission.
    form.addEventListener("submit", event => {
        event.preventDefault();
        clearResult();

        const file = fileInput.files[0];

        if (!file) {
            showError("Please select an image first.");
            return;
        }

        const formData = new FormData(form);
        const xhr = new XMLHttpRequest();

        xhr.open("POST", "/convert/image");

        convertButton.disabled = true;
        convertButton.textContent = "Converting...";

        progressSection.hidden = false;
        progressBar.value = 0;
        progressText.textContent = "Uploading image...";

        xhr.upload.addEventListener("progress", event => {
            if (event.lengthComputable) {
                const percent = Math.round(
                    (event.loaded / event.total) * 100
                );

                progressBar.value = percent;
                progressText.textContent = `Uploading: ${percent}%`;
            }
        });

        xhr.upload.addEventListener("load", () => {
            progressText.textContent = "Processing image...";
        });

        xhr.addEventListener("load", () => {
            if (xhr.status !== 200) {
                let message = "Conversion failed. Please try another image.";

                try {
                    const response = JSON.parse(xhr.responseText);
                    if (response.detail) message = response.detail;
                } catch (_) {}

                showError(message);
                return;
            }

            const blob = xhr.response;
            const extension = outputFormat.value;

            const originalStem = file.name.replace(/\.[^/.]+$/, "");
            const downloadName = `${originalStem}_converted.${extension}`;

            const downloadUrl = URL.createObjectURL(blob);
            const link = document.createElement("a");

            link.href = downloadUrl;
            link.download = downloadName;

            document.body.appendChild(link);
            link.click();
            link.remove();

            setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);

            progressBar.value = 100;
            progressText.textContent = "Conversion finished.";

            resultFileName.textContent = `File: ${downloadName}`;
            resultFileSize.textContent = `Converted size: ${formatBytes(blob.size)}`;

            const difference = blob.size - file.size;
            const percentage = Math.abs(
                (difference / file.size) * 100
            ).toFixed(1);

            if (difference < 0) {
                sizeDifference.textContent =
                    `Reduced by ${formatBytes(-difference)} (${percentage}%).`;
            } else if (difference > 0) {
                sizeDifference.textContent =
                    `Increased by ${formatBytes(difference)} (${percentage}%).`;
            } else {
                sizeDifference.textContent = "File size unchanged.";
            }

            resultSection.hidden = false;
        });

        xhr.addEventListener("error", () => {
            showError("A network error occurred. Please try again.");
        });

        xhr.addEventListener("loadend", () => {
            convertButton.disabled = false;
            convertButton.textContent = "Convert Image";
        });

        xhr.responseType = "blob";
        xhr.send(formData);
    });
});
