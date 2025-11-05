const { createApp } = Vue;

createApp({
    data() {
    return {
        source: 'live',
        selectedObjects: [],
        objects: [],
        videoStarted: false,
        uploading: false,
        uploadedPath: '',
        starting: false,
        streamUrl: ''
    };
    },
    mounted() {
    // Charger les classes depuis le backend (classes COCO du modèle)
    fetch('/classes')
        .then(r => r.json())
        .then(list => { this.objects = list; })
        .catch(() => { this.objects = []; });
    },
    methods: {
    async handleFileUpload(event) {
        const file = event.target.files[0];
        if (!file) return;
        this.uploading = true;
        this.uploadedPath = '';
        const form = new FormData();
        form.append('file', file);
        try {
        const res = await fetch('/upload', { method: 'POST', body: form });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || 'Erreur de téléversement');
        this.uploadedPath = data.path;
        } catch (e) {
        alert(e.message || 'Échec du téléversement');
        } finally {
        this.uploading = false;
        }
    },
    startDetection() {
        if (this.source === 'file' && !this.uploadedPath) {
        alert('Veuillez importer une vidéo d\'abord.');
        return;
        }
        this.starting = true;
        const params = new URLSearchParams();
        params.set('source', this.source);
        if (this.selectedObjects.length) params.set('classes', this.selectedObjects.join(','));
        if (this.source === 'file') params.set('path', this.uploadedPath);
        this.streamUrl = `/stream?${params.toString()}`;
        this.videoStarted = true;
        this.starting = false;
    },
    stopDetection() {
        this.videoStarted = false;
        this.streamUrl = '';
    },
    handleStreamError() {
        this.videoStarted = false;
        this.starting = false;
        alert('Erreur lors de l\'ouverture du flux. Vérifiez la caméra ou le fichier.');
    }
    }
}).mount('#app');