const steps = ['step-1', 'step-2', 'step-3', 'step-success'];
let state = {
    fetchResults: null,
    country: '',
    limit: null,
    subject: '',
    emailBody: '',
    waBody: '',
    imageUrl: '',
    imageFile: null
};

function showStep(stepId) {
    steps.forEach(id => {
        const el = document.getElementById(id);
        if (id === stepId) el.classList.remove('hidden');
        else el.classList.add('hidden');
    });
}

function showLoader(show) {
    const el = document.getElementById('loader');
    if (show) el.classList.remove('hidden');
    else el.classList.add('hidden');
}

// Step 1: Fetch
document.getElementById('btn-fetch').addEventListener('click', async () => {
    state.country = document.getElementById('country').value.trim();
    const limitVal = document.getElementById('limit').value.trim();
    state.limit = limitVal ? parseInt(limitVal) : null;
    
    showLoader(true);
    try {
        const res = await fetch('/api/fetch_users', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ country: state.country || null, limit: state.limit || null })
        });
        
        if (!res.ok) throw new Error('Failed to fetch users');
        const data = await res.json();
        state.fetchResults = data;
        
        document.getElementById('res-total').textContent = data.total;
        document.getElementById('res-emails').textContent = data.emails;
        document.getElementById('res-phones').textContent = data.phones;
        
        document.getElementById('fetch-results').classList.remove('hidden');
        
        if (data.total > 0) {
            document.getElementById('btn-next-1').classList.remove('hidden');
        } else {
            document.getElementById('btn-next-1').classList.add('hidden');
            alert('No users found with these criteria.');
        }
    } catch (err) {
        alert('Error: ' + err.message);
    } finally {
        showLoader(false);
    }
});

document.getElementById('btn-next-1').addEventListener('click', () => showStep('step-2'));

// Step 2: Compose
document.getElementById('image-url').addEventListener('input', (e) => {
    const url = e.target.value.trim();
    const previewBox = document.getElementById('image-preview');
    const img = document.getElementById('preview-img');
    if (url) {
        img.src = url;
        previewBox.classList.remove('hidden');
        document.getElementById('image-file').value = ''; // clear file
    } else if (!document.getElementById('image-file').files[0]) {
        img.src = '';
        previewBox.classList.add('hidden');
    }
});

document.getElementById('image-file').addEventListener('change', (e) => {
    const file = e.target.files[0];
    const previewBox = document.getElementById('image-preview');
    const img = document.getElementById('preview-img');
    if (file) {
        const url = URL.createObjectURL(file);
        img.src = url;
        previewBox.classList.remove('hidden');
        document.getElementById('image-url').value = ''; // clear URL
    } else if (!document.getElementById('image-url').value.trim()) {
        img.src = '';
        previewBox.classList.add('hidden');
    }
});

document.getElementById('btn-back-2').addEventListener('click', () => showStep('step-1'));

document.getElementById('btn-next-2').addEventListener('click', () => {
    state.subject = document.getElementById('subject').value.trim();
    state.emailBody = document.getElementById('email-body').value.trim();
    state.waBody = document.getElementById('wa-body').value.trim();
    state.imageUrl = document.getElementById('image-url').value.trim();
    state.imageFile = document.getElementById('image-file').files[0] || null;
    
    if (!state.subject || !state.emailBody || !state.waBody) {
        alert('Please fill in all message fields (Subject, Email Body, WhatsApp Message).');
        return;
    }
    
    // Update review screen
    document.getElementById('rev-emails').textContent = state.fetchResults.emails;
    document.getElementById('rev-phones').textContent = state.fetchResults.phones;
    document.getElementById('rev-sub').textContent = state.subject;
    
    showStep('step-3');
});

// Step 3: Review & Send
document.getElementById('btn-back-3').addEventListener('click', () => showStep('step-2'));

document.getElementById('btn-send').addEventListener('click', async () => {
    showLoader(true);
    try {
        const formData = new FormData();
        if (state.country) formData.append('country', state.country);
        if (state.limit) formData.append('limit', state.limit);
        formData.append('subject', state.subject);
        formData.append('email_body', state.emailBody);
        formData.append('wa_body', state.waBody);
        if (state.imageUrl) formData.append('image_url', state.imageUrl);
        if (state.imageFile) formData.append('image_file', state.imageFile);
        
        const res = await fetch('/api/send_notifications', {
            method: 'POST',
            body: formData
        });
        
        if (!res.ok) throw new Error('Failed to start notifications');
        
        showStep('step-success');
    } catch (err) {
        alert('Error: ' + err.message);
    } finally {
        showLoader(false);
    }
});

// Success: Restart
document.getElementById('btn-restart').addEventListener('click', () => {
    // Reset state & form
    document.getElementById('fetch-results').classList.add('hidden');
    document.getElementById('btn-next-1').classList.add('hidden');
    document.getElementById('image-preview').classList.add('hidden');
    
    document.querySelectorAll('input, textarea').forEach(el => el.value = '');
    state = { fetchResults: null, country: '', limit: null, subject: '', emailBody: '', waBody: '', imageUrl: '', imageFile: null };
    
    showStep('step-1');
});
