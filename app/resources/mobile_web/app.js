document.addEventListener('DOMContentLoaded', () => {
    // UI Elements
    const tabs = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    const fileInput = document.getElementById('file-input');
    const btnSelectFile = document.getElementById('btn-select-file');
    const btnCamera = document.getElementById('btn-camera');
    const fileList = document.getElementById('file-list');
    const fileCount = document.getElementById('file-count');
    const uploadActions = document.getElementById('upload-actions');
    const btnStartUpload = document.getElementById('btn-start-upload');
    
    // State
    let selectedFiles = [];
    let token = new URLSearchParams(window.location.search).get('token') || sessionStorage.getItem('token');
    
    if (token) {
        sessionStorage.setItem('token', token);
        // Clean URL
        window.history.replaceState({}, document.title, window.location.pathname);
    } else {
        showToast("Lỗi: Không tìm thấy Token xác thực!", true);
    }

    // Tabs logic
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            tab.classList.add('active');
            document.getElementById(tab.dataset.tab).classList.add('active');
        });
    });

    // File selection
    btnSelectFile.addEventListener('click', () => fileInput.click());
    
    btnCamera.addEventListener('click', () => {
        fileInput.setAttribute('capture', 'environment');
        fileInput.setAttribute('accept', 'image/*,video/*');
        fileInput.click();
        // reset after use
        setTimeout(() => {
            fileInput.removeAttribute('capture');
            fileInput.removeAttribute('accept');
        }, 1000);
    });

    fileInput.addEventListener('change', (e) => {
        selectedFiles = Array.from(e.target.files);
        updateFileList();
    });

    function updateFileList() {
        fileList.innerHTML = '';
        fileCount.textContent = selectedFiles.length;
        
        if (selectedFiles.length === 0) {
            fileList.innerHTML = '<li class="empty-state">Chưa chọn file nào</li>';
            uploadActions.classList.add('hidden');
            return;
        }

        uploadActions.classList.remove('hidden');
        selectedFiles.forEach((file, index) => {
            const li = document.createElement('li');
            const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
            li.innerHTML = `
                <span class="file-name" style="max-width:70%; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${file.name}</span>
                <span class="file-size text-muted">${sizeMB} MB</span>
            `;
            fileList.appendChild(li);
        });
    }

    // Upload logic placeholder
    btnStartUpload.addEventListener('click', async () => {
        if (selectedFiles.length === 0) return;
        
        // MVP: Upload files sequentially
        const progressContainer = document.getElementById('progress-container');
        const progressBar = document.getElementById('progress-bar');
        const progressText = document.getElementById('progress-text');
        
        progressContainer.classList.remove('hidden');
        uploadActions.classList.add('hidden');

        for (let i = 0; i < selectedFiles.length; i++) {
            const file = selectedFiles[i];
            progressText.textContent = `Đang gửi ${i + 1}/${selectedFiles.length}...`;
            
            try {
                const formData = new FormData();
                formData.append('file', file);
                
                // Use XMLHttpRequest for progress tracking
                await new Promise((resolve, reject) => {
                    const xhr = new XMLHttpRequest();
                    xhr.open('POST', '/api/upload', true);
                    xhr.setRequestHeader('Authorization', `Bearer ${token}`);
                    
                    xhr.upload.onprogress = (e) => {
                        if (e.lengthComputable) {
                            const percentComplete = (e.loaded / e.total) * 100;
                            progressBar.style.width = percentComplete + '%';
                        }
                    };
                    
                    xhr.onload = () => {
                        if (xhr.status === 200) resolve();
                        else reject(new Error(xhr.responseText));
                    };
                    
                    xhr.onerror = () => reject(new Error("Network error"));
                    xhr.send(formData);
                });
                
            } catch (error) {
                showToast("Lỗi khi gửi file: " + file.name, true);
                console.error(error);
                break;
            }
        }
        
        progressBar.style.width = '100%';
        progressText.textContent = "Hoàn tất!";
        showToast("Đã gửi thành công!");
        
        setTimeout(() => {
            progressContainer.classList.add('hidden');
            progressBar.style.width = '0%';
            selectedFiles = [];
            fileInput.value = '';
            updateFileList();
        }, 2000);
    });

    // Tab Nhận từ máy tính
    const sharedList = document.getElementById('shared-list');
    
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            tab.classList.add('active');
            const targetId = tab.dataset.tab;
            document.getElementById(targetId).classList.add('active');
            
            if (targetId === 'download-tab') {
                fetchSharedFiles();
            }
        });
    });

    async function fetchSharedFiles() {
        try {
            const res = await fetch(`/api/shared-files?token=${token}`);
            if (!res.ok) throw new Error("Không thể tải danh sách");
            
            const data = await res.json();
            const files = data.files;
            
            sharedList.innerHTML = '';
            if (files.length === 0) {
                sharedList.innerHTML = '<li class="empty-state">Không có file nào đang chia sẻ</li>';
                return;
            }
            
            files.forEach(file => {
                const li = document.createElement('li');
                const sizeMB = (file.size / (1024 * 1024)).toFixed(2);
                
                li.innerHTML = `
                    <div style="max-width:70%;">
                        <div class="file-name" style="font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${file.name}</div>
                        <div class="file-size text-muted" style="font-size:0.8rem;">${sizeMB} MB</div>
                    </div>
                    <a href="/api/download/${file.id}?token=${token}" class="btn-small primary" download="${file.name}">Tải xuống</a>
                `;
                sharedList.appendChild(li);
            });
        } catch (error) {
            showToast("Lỗi: " + error.message, true);
        }
    }

    // Toast utility
    function showToast(message, isError = false) {
        const toast = document.getElementById('toast');
        toast.textContent = message;
        toast.style.backgroundColor = isError ? 'var(--danger)' : 'var(--text-main)';
        toast.classList.add('show');
        setTimeout(() => toast.classList.remove('show'), 3000);
    }
});
