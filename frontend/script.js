const API_URL = 'http://localhost:5000/api';

document.addEventListener('DOMContentLoaded', () => {
    // Initial fetches
    fetchDevices();
    fetchTests();
    fetchGlobalStats();

    // Event Listeners for Device Management
    document.getElementById('device-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const name = document.getElementById('device-name').value;
        const type = document.getElementById('device-type').value;
        const status = document.getElementById('device-status').value;
        const groups = document.getElementById('device-groups').value.split(',').map(g => g.trim()).filter(g => g);

        try {
            const response = await fetch(`${API_URL}/devices/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, type, status, groups })
            });
            if (response.ok) {
                document.getElementById('device-form').reset();
                fetchDevices();
            } else {
                const errorData = await response.json();
                alert(`Error adding device: ${errorData.error}`);
            }
        } catch (error) {
            console.error('Error adding device:', error);
        }
    });

    document.getElementById('apply-device-filters').addEventListener('click', fetchDevices);

    // Event Listeners for Test Data Upload
    document.getElementById('test-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const device_id = document.getElementById('test-device-id').value;
        const test_name = document.getElementById('test-name').value;
        const test_date = document.getElementById('test-date').value;
        const status = document.getElementById('test-status').value;
        const reason = document.getElementById('test-reason').value;
        const fix_suggestions = document.getElementById('test-fix-suggestions').value;
        let log_data = {};
        try {
            log_data = JSON.parse(document.getElementById('test-log-data').value || '{}');
        } catch (e) {
            alert('Invalid JSON for Log Data');
            return;
        }

        try {
            const response = await fetch(`${API_URL}/tests/`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ device_id, test_name, test_date, status, reason, fix_suggestions, log_data })
            });
            if (response.ok) {
                document.getElementById('test-form').reset();
                fetchTests();
                fetchGlobalStats();
            } else {
                const errorData = await response.json();
                alert(`Error adding test: ${errorData.error}`);
            }
        } catch (error) {
            console.error('Error adding test:', error);
        }
    });

    // Event Listeners for Test History
    document.getElementById('apply-test-filters').addEventListener('click', fetchTests);
    document.getElementById('refresh-tests').addEventListener('click', fetchTests);

    // Device Details Modal functionality
    const modal = document.getElementById('device-details-modal');
    const closeButton = document.querySelector('.close-button');

    closeButton.addEventListener('click', () => {
        modal.style.display = 'none';
    });

    window.addEventListener('click', (e) => {
        if (e.target == modal) {
            modal.style.display = 'none';
        }
    });
});

// --- Fetch Functions ---

async function fetchDevices() {
    try {
        const statusFilter = document.getElementById('filter-device-status').value;
        const typeFilter = document.getElementById('filter-device-type').value;
        const groupFilter = document.getElementById('filter-device-group').value;

        let queryString = '';
        if (statusFilter) queryString += `status=${statusFilter}&`;
        if (typeFilter) queryString += `type=${typeFilter}&`;
        if (groupFilter) queryString += `group=${groupFilter}&`;
        
        const response = await fetch(`${API_URL}/devices/?${queryString}`);
        const devices = await response.json();
        
        const list = document.getElementById('device-list');
        const select = document.getElementById('test-device-id');
        
        list.innerHTML = '';
        select.innerHTML = '<option value="">Select Device</option>';
        
        devices.forEach(device => {
            const li = document.createElement('li');
            li.innerHTML = `
                <strong>${device.name}</strong> (${device.type}) - ${device.status}
                ${device.groups ? `<br><small>Groups: ${device.groups.join(', ')}</small>` : ''}
            `;
            li.dataset.deviceId = device._id.$oid || device._id; 
            li.addEventListener('click', () => showDeviceDetails(device));
            list.appendChild(li);
            
            const option = document.createElement('option');
            option.value = device._id.$oid || device._id; 
            option.textContent = device.name;
            select.appendChild(option);
        });
    } catch (error) {
        console.error('Error fetching devices:', error);
    }
}

async function showDeviceDetails(device) {
    const modal = document.getElementById('device-details-modal');
    document.getElementById('modal-device-name').textContent = device.name;
    document.getElementById('modal-device-type').textContent = device.type;
    document.getElementById('modal-device-status').textContent = device.status;
    document.getElementById('modal-device-groups').textContent = device.groups ? device.groups.join(', ') : 'None';

    const deviceId = device._id.$oid || device._id;

    // Fetch and display device-specific test summary
    try {
        const summaryResponse = await fetch(`${API_URL}/tests/device/${deviceId}/summary`);
        const summary = await summaryResponse.json();
        const summaryList = document.getElementById('modal-device-summary');
        summaryList.innerHTML = '';
        if (summary.length > 0) {
            summary.forEach(item => {
                const li = document.createElement('li');
                li.textContent = `${item._id}: ${item.count}`;
                summaryList.appendChild(li);
            });
        } else {
            summaryList.innerHTML = '<li>No test summary available.</li>';
        }
    } catch (error) {
        console.error('Error fetching device test summary:', error);
    }

    // Fetch and display recent test results
    try {
        const recentCount = parseInt(document.getElementById('recent-test-count').textContent);
        const recentTestsResponse = await fetch(`${API_URL}/tests/device/${deviceId}/recent/${recentCount}`);
        const recentTests = await recentTestsResponse.json();
        const recentTestsList = document.getElementById('modal-recent-tests');
        recentTestsList.innerHTML = '';
        if (recentTests.length > 0) {
            recentTests.forEach(test => {
                const li = document.createElement('li');
                li.textContent = `[${new Date(test.test_date).toLocaleString()}] ${test.test_name} - ${test.status} ${test.reason ? `(${test.reason})` : ''}`;
                recentTestsList.appendChild(li);
            });
        } else {
            recentTestsList.innerHTML = '<li>No recent tests available.</li>';
        }
    } catch (error) {
        console.error('Error fetching recent device tests:', error);
    }

    modal.style.display = 'block';
}

async function fetchTests() {
    try {
        const start_date = document.getElementById('filter-test-start-date').value;
        const end_date = document.getElementById('filter-test-end-date').value;
        const search_keyword = document.getElementById('filter-test-search').value;

        let queryString = '';
        if (start_date) queryString += `start_date=${start_date}:00.000Z&`; // Append seconds and Z for UTC
        if (end_date) queryString += `end_date=${end_date}:00.000Z&`;     // Append seconds and Z for UTC
        if (search_keyword) queryString += `search=${search_keyword}&`;
        
        const response = await fetch(`${API_URL}/tests/?${queryString}`);
        const tests = await response.json();
        
        // Fetch all devices to map device_id to device_name
        const devicesResponse = await fetch(`${API_URL}/devices/`);
        const devices = await devicesResponse.json();
        const deviceMap = new Map();
        devices.forEach(d => deviceMap.set(d._id.$oid || d._id, d.name));

        const tbody = document.getElementById('test-table-body');
        tbody.innerHTML = '';
        
        tests.forEach(test => {
            const tr = document.createElement('tr');
            tr.innerHTML = `
                <td>${deviceMap.get(test.device_id) || test.device_id}</td>
                <td>${test.test_name}</td>
                <td>${new Date(test.test_date).toLocaleString()}</td>
                <td class="status-${test.status.toLowerCase()}">${test.status}</td>
                <td>${test.reason || 'N/A'}</td>
                <td>${test.fix_suggestions || 'N/A'}</td>
                <td><pre>${JSON.stringify(test.log_data, null, 2) || 'N/A'}</pre></td>
            `;
            tbody.appendChild(tr);
        });
    } catch (error) {
        console.error('Error fetching tests:', error);
    }
}

async function fetchGlobalStats() {
    try {
        // Fetch top failure reasons
        const reasonsResponse = await fetch(`${API_URL}/tests/top_failure_reasons`);
        const reasons = await reasonsResponse.json();
        const failureReasonsList = document.getElementById('failure-reasons-list');
        failureReasonsList.innerHTML = '';
        if (reasons.length > 0) {
            reasons.forEach(item => {
                const li = document.createElement('li');
                li.textContent = `${item._id}: ${item.count} occurrences`;
                failureReasonsList.appendChild(li);
            });
        } else {
            failureReasonsList.innerHTML = '<li>No failure reasons found.</li>';
        }

        // Fetch test aggregation by name
        const aggregationResponse = await fetch(`${API_URL}/tests/aggregation_by_test_name`);
        const aggregation = await aggregationResponse.json();
        const testAggregationList = document.getElementById('test-aggregation-list');
        testAggregationList.innerHTML = '';
        if (aggregation.length > 0) {
            aggregation.forEach(item => {
                const li = document.createElement('li');
                li.innerHTML = `<strong>${item._id}</strong>: Total Runs: ${item.total_runs}, Passed: ${item.passed_runs}, Failed: ${item.failed_runs}`;
                testAggregationList.appendChild(li);
            });
        } else {
            testAggregationList.innerHTML = '<li>No test aggregation data available.</li>';
        }

    } catch (error) {
        console.error('Error fetching global stats:', error);
    }
}
