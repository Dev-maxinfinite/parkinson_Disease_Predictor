// Form validation and dynamic features
document.addEventListener('DOMContentLoaded', function() {
    // Auto-fill sample data for testing
    const sampleDataBtn = document.getElementById('sampleDataBtn');
    if (sampleDataBtn) {
        sampleDataBtn.addEventListener('click', function() {
            const sampleData = {
                'MDVP:Fo(Hz)': 119.992,
                'MDVP:Fhi(Hz)': 157.302,
                'MDVP:Flo(Hz)': 74.997,
                'MDVP:Jitter(%)': 0.00784,
                'MDVP:Jitter(Abs)': 0.00007,
                'MDVP:RAP': 0.00370,
                'MDVP:PPQ': 0.00554,
                'Jitter:DDP': 0.01109,
                'MDVP:Shimmer': 0.04374,
                'MDVP:Shimmer(dB)': 0.426,
                'Shimmer:APQ3': 0.02182,
                'Shimmer:APQ5': 0.03130,
                'MDVP:APQ': 0.02971,
                'Shimmer:DDA': 0.06545,
                'NHR': 0.02211,
                'HNR': 21.033,
                'RPDE': 0.414783,
                'DFA': 0.815285,
                'spread1': -4.813031,
                'spread2': 0.266482,
                'D2': 2.301442,
                'PPE': 0.284654
            };
            
            for (const [key, value] of Object.entries(sampleData)) {
                const input = document.querySelector(`[name="${key}"]`);
                if (input) {
                    input.value = value;
                }
            }
        });
    }
    
    // Form submission with AJAX
    const predictionForm = document.getElementById('predictionForm');
    if (predictionForm) {
        predictionForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const submitBtn = document.getElementById('submitBtn');
            const resultDiv = document.getElementById('result');
            const loadingDiv = document.getElementById('loading');
            
            submitBtn.disabled = true;
            loadingDiv.classList.remove('hidden');
            resultDiv.classList.add('hidden');
            
            try {
                const formData = new FormData(this);
                const response = await fetch('/predict', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                
                if (data.success) {
                    // Show result with animation
                    resultDiv.innerHTML = `
                        <div class="p-6 rounded-lg shadow-lg ${data.prediction === 'Parkinson Detected' ? 'result-positive' : 'result-negative'} text-white">
                            <h3 class="text-2xl font-bold mb-2">Prediction Result</h3>
                            <p class="text-4xl font-bold mb-4">${data.prediction}</p>
                            <p class="text-xl mb-2">Confidence: ${data.confidence}</p>
                            <div class="bg-white bg-opacity-20 p-4 rounded">
                                <p class="mb-1">Parkinson Probability: ${data.probabilities.parkinson}</p>
                                <p>No Parkinson Probability: ${data.probabilities.no_parkinson}</p>
                            </div>
                            <p class="mt-4 text-sm">Record ID: ${data.record_id}</p>
                        </div>
                    `;
                    resultDiv.classList.remove('hidden');
                    
                    // Show success message
                    showNotification('Prediction completed successfully!', 'success');
                    
                    // Clear form after successful submission (optional)
                    // this.reset();
                } else {
                    throw new Error(data.error);
                }
            } catch (error) {
                resultDiv.innerHTML = `
                    <div class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
                        <strong>Error:</strong> ${error.message}
                    </div>
                `;
                resultDiv.classList.remove('hidden');
                showNotification('Error making prediction', 'error');
            } finally {
                submitBtn.disabled = false;
                loadingDiv.classList.add('hidden');
            }
        });
    }
    
    // Delete prediction record
    document.querySelectorAll('.delete-btn').forEach(btn => {
        btn.addEventListener('click', async function() {
            const id = this.dataset.id;
            if (confirm('Are you sure you want to delete this record?')) {
                try {
                    const response = await fetch(`/api/predictions/${id}`, {
                        method: 'DELETE'
                    });
                    
                    const data = await response.json();
                    if (data.success) {
                        this.closest('tr').remove();
                        showNotification('Record deleted successfully', 'success');
                    }
                } catch (error) {
                    showNotification('Error deleting record', 'error');
                }
            }
        });
    });
    
    // Update dashboard stats
    async function updateStats() {
        try {
            const response = await fetch('/api/stats');
            const data = await response.json();
            
            // Update stats cards
            document.getElementById('totalPredictions').textContent = data.total;
            document.getElementById('positiveCases').textContent = data.positive;
            document.getElementById('negativeCases').textContent = data.negative;
            
            // Update progress bars
            document.getElementById('positiveBar').style.width = `${data.positive_percentage}%`;
            document.getElementById('negativeBar').style.width = `${data.negative_percentage}%`;
        } catch (error) {
            console.error('Error updating stats:', error);
        }
    }
    
    // Notification function
    function showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 px-6 py-3 rounded-lg shadow-lg text-white ${
            type === 'success' ? 'bg-green-500' : 
            type === 'error' ? 'bg-red-500' : 
            'bg-blue-500'
        }`;
        notification.textContent = message;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }
    
    // Initialize stats update if on dashboard
    if (window.location.pathname === '/dashboard') {
        updateStats();
        setInterval(updateStats, 30000); // Update every 30 seconds
    }
});