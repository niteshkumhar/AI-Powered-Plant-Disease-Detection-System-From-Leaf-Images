{% extends 'base.html' %}

{% block title %}Neural Dashboard - LeafLens AI{% endblock %}
{% block content %}
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<style>
    /* 1. High-End Variables & Animations */
    :root {
        --glass-white: rgba(255, 255, 255, 0.95);
        --obsidian: #0b120e;
        --forest: #1b4332;
        --mint: #74c69d;
        --soft-shadow: 0 20px 40px rgba(0, 0, 0, 0.04);
    }

    .dashboard-fade-in {
        animation: slideUpFade 0.8s cubic-bezier(0.2, 0.8, 0.2, 1);
    }

    @keyframes slideUpFade {
        from {
            opacity: 0;
            transform: translateY(30px);
        }

        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    /* 2. The Floating Welcome Surface */
    .welcome-surface {
        background: var(--glass-white);
        backdrop-filter: blur(10px);
        border-radius: 32px;
        padding: 40px;
        margin-bottom: 32px;
        box-shadow: var(--soft-shadow);
        border: 1px solid rgba(255, 255, 255, 0.5);
    }

    /* 3. The Diagnosis Lab (High-Tech Scanner) */
    .diagnosis-lab {
        background: white;
        border-radius: 32px;
        padding: 35px;
        height: 100%;
        box-shadow: var(--soft-shadow);
        border: 1px solid #f1f8f5;
    }

    .scan-zone {
        border: 2px dashed #d1e7dd;
        border-radius: 24px;
        height: 280px;
        position: relative;
        overflow: hidden;
        background: #fcfdfc;
        cursor: pointer;
        transition: 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    }

    .scan-zone:hover {
        border-color: var(--mint);
        background: #f1f8f5;
        transform: scale(0.99);
    }

    /* THE LASER SCAN ANIMATION */
    .scanning::after {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(to bottom, transparent, #2d6a4f, #74c69d, transparent);
        box-shadow: 0 0 15px #74c69d;
        z-index: 10;
        animation: laserScan 2.5s infinite linear;
    }

    @keyframes laserScan {
        0% {
            top: 0%;
        }

        50% {
            top: 100%;
        }

        100% {
            top: 0%;
        }
    }

    /* 4. Intelligence Cards */
    .intel-card {
        background: white;
        border-radius: 24px;
        padding: 25px;
        box-shadow: var(--soft-shadow);
        border: 1px solid #f1f1f1;
    }

    /* 5. Modern Stream (History) */
    .stream-container {
        max-height: 550px;
        overflow-y: auto;
        border-radius: 20px;
    }

    .stream-row {
        padding: 15px;
        border-bottom: 1px solid #f8faf9;
        transition: 0.3s;
        border-radius: 12px;
    }

    .stream-row:hover {
        background: #f8faf9;
        transform: translateX(5px);
    }

    @keyframes statusPulse {
        0% {
            transform: scale(0.9);
            opacity: 0.7;
        }

        50% {
            transform: scale(1.2);
            opacity: 1;
        }

        100% {
            transform: scale(0.9);
            opacity: 0.7;
        }
    }



    .tracking-widest {
        letter-spacing: 3px;
    }

    /* HIGH-END MIDNIGHT OBSIDIAN THEME */
    .neural-header-surface {
        background: linear-gradient(135deg, #0b120e 0%, #1b4332 100%);
        /* Deep dark green gradient */
        border-radius: 32px;
        padding: 45px;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.05);
        position: relative;
        overflow: hidden;
    }

    /* Glowing Mint Sublabel */
    .neural-sublabel {
        font-size: 0.7rem;
        color: #74c69d;
        /* Mint Green */
        letter-spacing: 2.5px;
        text-shadow: 0 0 10px rgba(116, 198, 157, 0.3);
    }

    /* Electric White Gradient for Name */
    .text-neural-gradient {
        background: linear-gradient(135deg, #ffffff 0%, #74c69d 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }

    /* Glass Stat Capsule */
    .neural-stat-capsule {
        background: rgba(255, 255, 255, 0.03);
        /* Glassmorphism effect */
        backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.1);
        transition: 0.3s ease;
        color: white;
    }

    .neural-stat-capsule:hover {
        background: rgba(255, 255, 255, 0.07);
        border-color: #74c69d;
        transform: translateY(-3px);
    }

    .stat-icon-square {
        background: rgba(116, 198, 157, 0.1);
        width: 38px;
        height: 38px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    /* Pulse Dot for "Live" status */
    .status-pulse-dot {
        background-color: #74c69d;
        box-shadow: 0 0 15px #74c69d;
    }

    .neural-legend-scroll::-webkit-scrollbar {
        width: 4px;
    }

    .neural-legend-scroll::-webkit-scrollbar-track {
        background: transparent;
    }

    .neural-legend-scroll::-webkit-scrollbar-thumb {
        background: #e1e8e5;
        border-radius: 10px;
    }

    .neural-legend-scroll::-webkit-scrollbar-thumb:hover {
        background: #2d6a4f;
    }

    .x-small {
        font-size: 0.7rem;
        letter-spacing: 0.5px;
    }
</style>

<div class="dashboard-fade-in px-3">
    {% with messages = get_flashed_messages(with_categories=true) %}
    {% if messages %}
    {% for category, message in messages %}
    {% if category != 'tracker_error' %} <div
        class="alert alert-success alert-dismissible fade show rounded-4 border-0 shadow-sm p-3 mb-4 animate__animated animate__fadeInDown"
        role="alert">
        <div class="d-flex align-items-center">
            <i class="fas fa-check-circle me-2"></i>
            <div class="fw-bold small">{{ message }}</div>
        </div>
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    </div>
    {% endif %}
    {% endfor %}
    {% endif %}
    {% endwith %}

    <div class="neural-header-surface mb-5 animate__animated animate__fadeIn">
        <div class="row align-items-center">
            <div class="col-md-8">
                <div class="d-flex align-items-center mb-2">
                    <div class="status-pulse-dot me-2"></div>
                    <span class="text-uppercase fw-bold neural-sublabel tracking-widest">LeafLens AI Dashboard</span>
                </div>
                <h1 class="text-white display-6 mb-0">
                    Welcome, <span class="text-neural-gradient">{{ current_user.email.split('@')[0].capitalize()
                        }}</span>
                </h1>
                <p class="text-white-50 small mt-2 mb-0">
                    <!-- <i class="fas fa-map-marker-alt me-1 text-success opacity-75"></i>  -->
                    Precision diagnostics for the plant diaeses
                </p>
            </div>

            <div class="col-md-4 text-md-end mt-4 mt-md-0">
                <div class="neural-stat-capsule d-inline-block p-3 text-start shadow-sm">
                    <span class="d-block text-white-50 fw-bold text-uppercase mb-1"
                        style="font-size: 0.6rem; letter-spacing: 1px;">AI Diaeses Predictions</span>
                    <div class="d-flex align-items-center">
                        <div class="stat-icon-square me-2">
                            <i class="fas fa-microscope text-success small"></i>
                        </div>
                        <div>
                            <span class="fw-bold h5 mb-0 text-white">{{ history|length }}</span>
                            <span class="small text-white-50 ms-1">Analyses</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <div class="row g-4 mb-5">
        <div class="col-lg-5">
            <div class="diagnosis-lab">
                <h5 class="fw-bold text-dark mb-4">New Prediction</h5>
                <form action="{{ url_for('predict') }}" method="post" enctype="multipart/form-data" id="predict-form">
                    <label class="scan-zone d-flex align-items-center justify-content-center flex-column"
                        id="drop-area">
                        <div id="placeholder-content" class="text-center">
                            <div class="bg-success bg-opacity-10 p-4 rounded-circle mb-3 d-inline-block">
                                <i class="fas fa-cloud-upload-alt fa-2x text-success"></i>
                            </div>
                            <p class="fw-bold text-dark mb-1">Select Leaf Sample</p>
                            <p class="text-muted small">JPG, PNG up to 5MB</p>
                        </div>

                        <div id="preview-content" class="d-none w-100 h-100">
                            <img id="image-preview" src="#" class="w-100 h-100" style="object-fit: cover;">
                        </div>

                        <input type="file" name="image" id="file-input" class="d-none" required accept="image/*">
                    </label>

                    <button type="submit" class="btn btn-success w-100 rounded-pill py-3 mt-4 fw-bold shadow-sm"
                        id="btn-predict">
                        Initialize AI Prediction
                    </button>
                </form>
            </div>
        </div>

        <div class="col-lg-7">
            <div class="row g-4 h-100">
                <div class="col-12">
                    <div class="intel-card h-100">
                        <h5 class="fw-bold text-dark mb-4">Recovery Comparison Tracker</h5>
                        <form action="{{ url_for('compare') }}" method="post" enctype="multipart/form-data">
                            <div class="row g-3">
                                <div class="col-md-6">
                                    <label class="small text-muted fw-bold mb-2 d-block">BASELINE RECORD</label>
                                    <select name="previous_scan_id"
                                        class="form-select border-0 bg-light py-3 px-3 rounded-3" required>
                                        <option value="" disabled selected>Select from history...</option>
                                        {% for pred in history %}
                                        <option value="{{ pred.id }}">{{ pred.timestamp.strftime('%d %b') }} - {{
                                            pred.prediction_text.replace('___', ' ') }}</option>
                                        {% endfor %}
                                    </select>
                                </div>
                                <div class="col-md-6">
                                    <label class="small text-muted fw-bold mb-2 d-block">CURRENT SAMPLE</label>
                                    <input type="file" name="image"
                                        class="form-control border-0 bg-light py-3 rounded-3" required>
                                </div>
                            </div>

                            <div class="mt-4">
                                {% with messages = get_flashed_messages(category_filter=["tracker_error"]) %}
                                {% for message in messages %}
                                <div
                                    class="alert text-danger small fw-bold mb-3 p-0 border-0 bg-transparent animate__animated animate__headShake">
                                    <i class="fas fa-exclamation-triangle me-1"></i> {{ message }}
                                </div>
                                {% endfor %}
                                {% endwith %}
                                <button type="submit" class="btn btn-outline-success w-100 rounded-pill py-3 fw-bold">
                                    Analyze & Comparison
                                </button>
                            </div>
                        </form>
                    </div>
                </div>

                <div class="col-12">
                    <div class="intel-card h-100 animate__animated animate__fadeIn">
                        <div class="d-flex justify-content-between align-items-center mb-4">
                            <h5 class="fw-bold text-dark mb-0">Plant Health Distribution</h5>
                            <span class="badge bg-success bg-opacity-10 text-success rounded-pill x-small px-3">Live
                                Neural Stream</span>
                        </div>

                        <div class="row align-items-center">
                            <div class="col-md-6 border-end">
                                <div style="height: 250px;" class="position-relative">
                                    <canvas id="diseaseChart"></canvas>
                                    <div class="position-absolute top-50 start-50 translate-middle text-center w-100"
                                        style="pointer-events: none;">
                                        <span class="d-block fw-bold text-dark h2 mb-0">{{ history|length }}</span>
                                        <span class="text-muted text-uppercase tracking-widest"
                                            style="font-size: 0.6rem;">Total Analyses</span>
                                    </div>
                                </div>
                            </div>

                            <div class="col-md-6">
                                <div id="custom-legend" class="neural-legend-scroll mt-4 mt-md-0 ps-md-4"
                                    style="max-height: 240px; overflow-y: auto; padding-right: 10px;">
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <div class="intel-card p-0 mb-5 overflow-hidden">
        <div class="px-4 py-3 d-flex justify-content-between align-items-center border-bottom bg-light bg-opacity-50">
            <h6 class="fw-bold mb-0 text-dark">Recent Diagnostic Stream</h6>
            {% if history %}
            {% if history %}
            <button class="btn btn-link text-danger text-decoration-none small fw-bold p-0" type="button"
                data-bs-toggle="modal" data-bs-target="#clearHistoryModal">
                Clear Records
            </button>
            {% endif %}
            {% endif %}
        </div>
        <div class="stream-container p-3">
            <table class="table table-borderless align-middle mb-0">
                <thead>
                    <tr class="small text-muted text-uppercase" style="letter-spacing: 1px;">
                        <th class="ps-3">Date</th>
                        <th>AI Identification</th>
                        <th>Confidence</th>
                        <th class="text-center">Verification</th>
                    </tr>
                </thead>
                <tbody>
                    {% for pred in history %}
                    <tr class="stream-row">
                        <td class="ps-3">
                            <div class="d-flex align-items-center">
                                <img src="{{ url_for('static', filename='uploads/' + pred.image_filename) }}"
                                    class="rounded-3 me-3 shadow-sm" width="55" height="42" style="object-fit: cover;">
                                <span class="small fw-bold text-muted">{{ pred.timestamp.strftime('%d %b') }}</span>
                            </div>
                        </td>
                        <td>
                            <a href="{{ url_for('disease_info', disease_name=pred.prediction_text) }}"
                                class="text-decoration-none fw-bold text-dark">
                                {{ pred.prediction_text.replace('___', ' ').replace('_', ' ') }}
                            </a>
                        </td>
                        <td>
                            <div class="d-flex align-items-center">
                                <div class="progress flex-grow-1 me-2" style="height: 5px; background: #eee;">
                                    <div class="progress-bar bg-success" style="width: {{ pred.confidence * 100 }}%">
                                    </div>
                                </div>
                                <span class="small text-muted fw-bold">{{ (pred.confidence * 100)|round(1) }}%</span>
                            </div>
                        </td>
                        <td class="text-center">
                            {% if pred.feedback %}
                            <span class="badge bg-light text-success border-success border rounded-pill">{{
                                pred.feedback }}</span>
                            {% else %}
                            <form action="{{ url_for('feedback', prediction_id=pred.id) }}" method="post"
                                class="d-inline">
                                <button name="feedback" value="Correct" class="btn btn-sm text-success p-1 mx-1"><i
                                        class="fas fa-check"></i></button>
                                <button name="feedback" value="Incorrect" class="btn btn-sm text-danger p-1 mx-1"><i
                                        class="fas fa-times"></i></button>
                            </form>
                            {% endif %}
                        </td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="4" class="text-center py-5 text-muted">No prediction found in stream.</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>

<script>
    // 1. LIVE PREVIEW & LASER SCAN TRIGGER
    const fileInput = document.getElementById('file-input');
    const predictForm = document.getElementById('predict-form');
    const dropArea = document.getElementById('drop-area');

    fileInput.addEventListener('change', function (e) {
        const file = e.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function (e) {
                document.getElementById('image-preview').src = e.target.result;
                document.getElementById('placeholder-content').classList.add('d-none');
                document.getElementById('preview-content').classList.remove('d-none');
            }
            reader.readAsDataURL(file);
        }
    });

    predictForm.addEventListener('submit', function () {
        // Start the Laser Animation when user clicks button
        dropArea.classList.add('scanning');
        document.getElementById('btn-predict').innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analyzing neural patterns...';
    });

    // 2. CHART.JS LOGIC
    const labelsData = {{ chart_labels| tojson if chart_labels else[] }};
    const valuesData = {{ chart_values| tojson if chart_values else[] }};

    // 2. 15-COLOR NEURAL PALETTE (Professional Industrial Greens/Greys)
    const neuralPalette = [
        '#1b4332', '#2d6a4f', '#40916c', '#52b788', '#74c69d',
        '#95d5b2', '#b7e4c7', '#d8f3dc', '#081c15', '#11291f',
        '#2d6a4f', '#40916c', '#52b788', '#74c69d', '#95d5b2'
    ];

    if (labelsData.length > 0) {
        // 3. CHART INITIALIZATION
        const ctx = document.getElementById('diseaseChart').getContext('2d');
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labelsData,
                datasets: [{
                    data: valuesData,
                    backgroundColor: neuralPalette.slice(0, labelsData.length),
                    borderWidth: 0,
                    hoverOffset: 15
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                cutout: '82%', // Thin, high-end circle look
                plugins: { legend: { display: false } }
            }
        });

        // 4. LEGEND CONSTRUCTION (Fills the right side)
        const legendContainer = document.getElementById('custom-legend');
        const total = valuesData.reduce((a, b) => a + b, 0);

        labelsData.forEach((label, index) => {
            const percentage = ((valuesData[index] / total) * 100).toFixed(0);
            legendContainer.innerHTML += `
                <div class="d-flex align-items-center justify-content-between py-2 mb-2 border-bottom border-light animate__animated animate__fadeInRight" 
                     style="animation-delay: ${index * 0.05}s;">
                    <div class="d-flex align-items-center">
                        <div style="width: 10px; height: 10px; border-radius: 50%; background-color: ${neuralPalette[index]}; margin-right: 12px; box-shadow: 0 0 10px ${neuralPalette[index]}44;"></div>
                        <span class="fw-bold text-dark" style="font-size: 0.75rem;">${label.replace('___', ' ').replace('_', ' ')}</span>
                    </div>
                    <span class="badge bg-light text-muted rounded-pill px-3" style="font-size: 0.65rem;">${percentage}%</span>
                </div>
            `;
        });
    } else {
        document.getElementById('custom-legend').innerHTML = '<p class="text-muted small">Awaiting neural stream data...</p>';
    }
</script>
<div class="modal fade" id="clearHistoryModal" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content border-0 shadow-lg rounded-4">
            <div class="modal-body text-center p-5">
                <div class="bg-danger bg-opacity-10 d-inline-flex p-3 rounded-circle mb-4">
                    <i class="fas fa-trash-alt fa-2x text-danger"></i>
                </div>
                <h4 class="fw-bold">Delete all records?</h4>
                <p class="text-secondary small">This will permanently remove all data from backend. This cannot be
                    undone.</p>
                <div class="mt-4">
                    <button type="button" class="btn btn-light rounded-pill px-4 me-2"
                        data-bs-dismiss="modal">Cancel</button>
                    <form action="{{ url_for('clear_history') }}" method="POST" class="d-inline">
                        <button type="submit" class="btn btn-danger rounded-pill px-4 fw-bold shadow-sm">Yes, Delete
                            All</button>
                    </form>
                </div>
            </div>
        </div>
    </div>
</div>

{% endblock %}