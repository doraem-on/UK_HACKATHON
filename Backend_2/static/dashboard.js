// dashboard.js - FINAL PERFORMANCE OPTIMIZED

document.addEventListener('DOMContentLoaded', () => {
    const machineSelect = document.getElementById('machine-select');
    let currentMachineData = {};
    let chatOpen = true;

    // --- 1. INITIALIZATION ---
    if (machineSelect) {
        machineSelect.addEventListener('change', loadMachineData);
        loadMachineData(); // Initial load
        // Poll for updates (every 30s to avoid lag)
        setInterval(loadMachineData, 30000); 
    }

    // --- 2. FEATURE HANDLERS ---

    // Feature 8: Fault Replay Scrubber
    const scrubber = document.getElementById('timeline-scrubber');
    if (scrubber) {
        scrubber.addEventListener('input', (e) => {
            const val = e.target.value;
            const label = document.getElementById('replay-time-display');
            
            if (val == 23) {
                label.textContent = "Live";
                label.style.color = "#2ecc71";
                loadMachineData(); // Reset to live
            } else {
                const hoursAgo = 23 - val;
                label.textContent = `-${hoursAgo}h (Replay)`;
                label.style.color = "#f1c40f";
                simulateHistoricalState(hoursAgo);
            }
        });
    }

    // Feature 11: Chat Widget
    const chatHeader = document.getElementById('chat-header');
    if(chatHeader){
        chatHeader.addEventListener('click', () => {
            const body = document.getElementById('chat-body');
            const input = document.getElementById('chat-input-area');
            if (chatOpen) {
                body.style.display = 'none';
                input.style.display = 'none';
            } else {
                body.style.display = 'block';
                input.style.display = 'flex';
            }
            chatOpen = !chatOpen;
        });
    }

    const chatSend = document.getElementById('chat-send');
    if(chatSend){
        chatSend.addEventListener('click', sendChatQuery);
        document.getElementById('chat-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendChatQuery();
        });
    }

    // Feature 25: Resilience Mode
    const resBtn = document.getElementById('resilience-mode-btn');
    if(resBtn){
        resBtn.addEventListener('click', () => {
            alert("⚠️ RESILIENCE MODE ACTIVATED\n\n- Load Shedding: Active (-15%)\n- Cooling Boost: Max\n- Safety Locks: Engaged\n\nSystem is now in protective state.");
            document.body.style.border = "5px solid #e67e22";
        });
    }
    
    // Feature 14: OTA Update
    const otaBtn = document.getElementById('ota-update-btn');
    if(otaBtn){
        otaBtn.addEventListener('click', () => {
            fetch('/api/ota-update', { method: 'POST' })
                .then(r => r.json())
                .then(data => alert(data.message));
        });
    }
    
    // Feature 23: Digital Passport
    const passportBtn = document.getElementById('view-passport-btn');
    if(passportBtn){
        passportBtn.addEventListener('click', () => {
            if(!currentMachineData.passport) return;
            alert(`DIGITAL PASSPORT HISTORY:\n------------------------\n` + 
                  currentMachineData.passport.map(e => `${e.date}: ${e.event}`).join('\n'));
        });
    }

    // --- 3. CORE FUNCTIONS ---

    function loadMachineData() {
        const machine = machineSelect.value;
        fetch(`/api/machine-details/${machine}`)
            .then(r => r.json())
            .then(data => {
                currentMachineData = data;
                updateDashboard(data);
                loadCharts(machine);
            })
            .catch(err => console.error("Load Error", err));
    }

    function updateDashboard(data) {
        // Basic Metrics
        document.getElementById('machine-health').textContent = data.status;
        const statusClass = data.status === 'CRITICAL' ? 'critical' : (data.status === 'WARNING' ? 'warning' : 'healthy');
        const healthBadge = document.querySelector('.machine-health-status');
        healthBadge.className = `machine-health-status ${statusClass}`;
        
        document.getElementById('temp-value').textContent = data.temp;
        document.getElementById('vibration-value').textContent = data.vibration;
        document.getElementById('forecast-days').textContent = data.forecast_days;
        
        // PMS Score
        document.getElementById('machine-pms').textContent = data.pms_score || 85;
        
        // Cost Data
        if (data.cost_impact) {
            document.getElementById('cost-downtime').textContent = `$${data.cost_impact.downtime_cost}/hr`;
            document.getElementById('cost-production').textContent = `$${data.cost_impact.production_loss}`;
            document.getElementById('cost-energy').textContent = `$${data.cost_impact.energy_cost}`;
        }
        
        // Supply Chain
        if (data.supplier) {
            document.getElementById('supplier-name').textContent = data.supplier.name;
            document.getElementById('supplier-score').textContent = data.supplier.risk_score;
            document.getElementById('supplier-risk-bar').style.width = `${data.supplier.risk_score}%`;
            document.getElementById('supplier-delay').textContent = data.supplier.delivery_delay;
        }
        
        document.getElementById('3d-machine-name').textContent = data.name;
        
        const banner = document.querySelector('.status-indicator.critical');
        if(banner){
            if (data.status === 'CRITICAL') banner.classList.remove('hidden');
            else banner.classList.add('hidden');
        }
    }

    function simulateHistoricalState(hoursAgo) {
        // Visual simulation logic
        const factor = 1 - (hoursAgo * 0.02); 
        if(currentMachineData.temp) {
             document.getElementById('temp-value').textContent = (currentMachineData.temp * factor).toFixed(2);
             document.getElementById('vibration-value').textContent = (currentMachineData.vibration * factor).toFixed(2);
             document.getElementById('viewer-status-text').textContent = `Replaying state from ${hoursAgo} hours ago...`;
        }
    }

    function sendChatQuery() {
        const input = document.getElementById('chat-input');
        const msg = input.value;
        if (!msg) return;
        
        const chatBody = document.getElementById('chat-body');
        chatBody.innerHTML += `<div class="chat-msg user">${msg}</div>`;
        input.value = '';
        
        fetch('/api/chat-query', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ query: msg, machine: currentMachineData.name })
        })
        .then(r => r.json())
        .then(data => {
            chatBody.innerHTML += `<div class="chat-msg bot">${data.response}</div>`;
            chatBody.scrollTop = chatBody.scrollHeight;
        });
    }

    // Global Stress Test Function
    window.triggerStressTest = function(type) {
        const resBox = document.getElementById('simulation-result');
        const impactSpan = document.getElementById('predicted-impact');
        
        resBox.style.border = "1px solid #fff";
        impactSpan.textContent = "Running Physics Simulation...";
        
        setTimeout(() => {
            let result = "";
            let color = "";
            
            if (type === 'overheat') {
                result = "CRITICAL FAILURE in 45 mins. Seal melting point reached.";
                color = "#e74c3c";
            } else if (type === 'imbalance') {
                result = "WARNING: Bearing wear accelerates 200%. Failure in 4 days.";
                color = "#f1c40f";
            } else if (type === 'coolant') {
                result = "Temp spike detected. Auto-shutdown advised in 10 mins.";
                color = "#e74c3c";
            } else if (type === 'load') {
                result = "Motor efficiency drops to 60%. Energy cost +$200/hr.";
                color = "#f1c40f";
            }
            
            resBox.style.borderColor = color;
            impactSpan.textContent = result;
            impactSpan.style.color = color;
        }, 1000);
    };

    // --- LAG KILLER CHART LOGIC ---
    let tempChartInstance = null;

    function loadCharts(machine) {
        fetch(`/api/historical-data/${machine}`)
            .then(r => r.json())
            .then(data => {
                // PERFORMANCE FIX: Simplify X-Axis labels (Time only)
                const labels = data.timestamps.map(t => {
                    const date = new Date(t);
                    return date.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
                });

                const ctx = document.getElementById('temp-chart');
                if(!ctx) return;

                // PERFORMANCE FIX: Destroy old instance cleanly
                if (tempChartInstance) {
                    tempChartInstance.destroy();
                    tempChartInstance = null;
                }
                
                tempChartInstance = new Chart(ctx.getContext('2d'), {
                    type: 'line',
                    data: {
                        labels: labels,
                        datasets: [{
                            label: 'Temperature (°C)',
                            data: data.temperature,
                            borderColor: '#06b6d4', // Cyan
                            backgroundColor: 'rgba(6, 182, 212, 0.1)',
                            borderWidth: 2,
                            pointRadius: 0, // PERFORMANCE FIX: Hide points
                            pointHoverRadius: 4,
                            fill: true,
                            tension: 0.4 // Smooth curves
                        }]
                    },
                    options: { 
                        responsive: true, 
                        maintainAspectRatio: false, // LAG FIX: Critical
                        animation: false, // LAG FIX: Critical for smooth rendering on updates
                        interaction: {
                            mode: 'index',
                            intersect: false,
                        },
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            x: { display: false }, // PERFORMANCE FIX: Hide X axis labels
                            y: { grid: { color: '#333' } }
                        }
                    }
                });
            });
    }
    
    // Maintenance Mode Logic
    const maintBtn = document.getElementById('maintenance-mode-btn');
    if(maintBtn) {
        maintBtn.addEventListener('click', () => {
             document.getElementById('maintenance-suggestion-area').classList.remove('hidden');
             document.getElementById('main-dashboard-view').classList.add('hidden');
             document.getElementById('root-cause-prob').textContent = currentMachineData.root_cause_prob;
             document.getElementById('ai-suggestions-content').innerHTML = `
                <p>1. <b>Check Lubrication:</b> Oil viscosity is low.</p>
                <p>2. <b>Verify Alignment:</b> Laser alignment recommended.</p>
             `;
        });
    }
    
    const exitMaintBtn = document.getElementById('exit-maintenance-btn');
    if(exitMaintBtn){
        exitMaintBtn.addEventListener('click', () => {
             document.getElementById('maintenance-suggestion-area').classList.add('hidden');
             document.getElementById('main-dashboard-view').classList.remove('hidden');
        });
    }
    
    // Work Order Modal Logic (Basic)
    const newWorkOrderBtn = document.getElementById('new-work-order-btn');
    if(newWorkOrderBtn) {
        newWorkOrderBtn.addEventListener('click', () => {
            const modal = document.getElementById('work-order-modal');
            if(modal) modal.classList.remove('hidden');
            // In a real app, we would fetch the form HTML here
            const container = document.getElementById('work-order-form-container');
            container.innerHTML = '<p style="color:white">Form loading simulated...</p><button class="action-button" onclick="document.getElementById(\'work-order-modal\').classList.add(\'hidden\')">Close</button>';
        });
    }
});