# Centralized Test Data Management System

## Project Overview

This project provides a centralized system for managing test data and devices. It features a Flask-based backend API with MongoDB as the database, and a simple HTML/CSS/JavaScript frontend for interaction. The system allows for comprehensive management of devices, their attributes, and associated test results, including detailed test statistics and filtering capabilities.

## Features

The application offers the following functionalities:

### Device Management:
*   **Add Device:** Register new devices with a name, type, status, and optional groups/tags.
*   **View Devices:** Retrieve a list of all registered devices.
*   **View Device Details:** Get detailed information about a single device.
*   **Update Device:** Modify existing device information.
*   **Delete Device:** Remove a device from the system.
*   **Filter Devices:** Filter devices by status, type, or assigned groups.
*   **Bulk Device Status Update:** Update the status of multiple devices simultaneously.

### Test Data Management:
*   **Record Test Results:** Submit new test results for devices, including test name, date, status (pass/fail), reason for failure, fix suggestions, and optional log data.
*   **View Test History:** Retrieve a list of all recorded test results.
*   **View Test Details:** Get detailed information about a single test result.
*   **Update Test:** Modify existing test result information.
*   **Delete Test:** Remove a test result from the system.
*   **Filter Test Data:** Filter test results by device ID, date range (start and end dates), and search keywords within test names or reasons.
*   **Device-Specific Test Summary:** Get a pass/fail summary for a particular device.
*   **Top Failure Reasons:** Identify the most common reasons for test failures across all devices.
*   **Recent Test Results for a Device:** Retrieve a specified number of the most recent test results for a given device.
*   **Test Data Aggregation by Test Name:** View aggregated pass/fail counts and total runs for each unique test name.

## Technologies Used

*   **Backend:** Flask (Python), Pydantic
*   **Database:** MongoDB
*   **Containerization:** Docker, Docker Compose
*   **Frontend:** HTML, CSS, JavaScript

## Setup Instructions

Follow these steps to get the project up and running on your local machine.

### Prerequisites

Ensure you have the following installed:
*   [Docker](https://www.docker.com/products/docker-desktop)
*   [Docker Compose](https://docs.docker.com/compose/install/)

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/centralized-test-data-management.git
cd centralized-test-data-management
```

### 2. Environment Variables

Create a `.env` file in the root directory of the project based on `.env.example`. You might need to adjust the `MONGO_URI` if your MongoDB setup is different.

```
# .env
MONGO_URI=mongodb://mongodb:27017/test_data_mgmt
FLASK_APP=app.main
FLASK_ENV=development
PORT=5000
DEBUG=True
CORS_ORIGINS=http://localhost:5000
```

### 3. Run the Application

Start the Docker containers using Docker Compose. This will build the `app` service and start both the Flask application and MongoDB.

```bash
docker-compose up --build -d
```

To view the application logs:

```bash
docker-compose logs -f
```

### 4. Populate Sample Data (Optional)

To quickly populate your database with some initial devices and test results, you can use the following commands. First, get the device IDs:

```bash
docker-compose exec mongodb mongosh --eval 'db.devices.insertMany([
  { name: "Device A", type: "Sensor", status: "active", groups: ["group1", "locationA"] },
  { name: "Device B", type: "Actuator", status: "inactive", groups: ["group1", "locationB"] },
  { name: "Device C", type: "Sensor", status: "active", groups: ["group2", "locationA"] },
  { name: "Device D", type: "Controller", status: "maintenance", groups: ["group2", "locationC"] },
  { name: "Device E", type: "Sensor", status: "active", groups: ["group3", "locationB"] },
  { name: "Device F", type: "Actuator", status: "active", groups: ["group3", "locationA"] },
  { name: "Device G", type: "Controller", status: "inactive", groups: ["group1", "locationC"] },
  { name: "Device H", type: "Sensor", status: "active", groups: ["group2", "locationB"] },
  { name: "Device I", type: "Actuator", status: "maintenance", groups: ["group3", "locationC"] },
  { name: "Device J", type: "Sensor", status: "active", groups: ["group1", "locationA"] }
]);'
```

After inserting devices, retrieve their `_id` values to use in the test data insertion. You can use this command to see the inserted device IDs:

```bash
docker-compose exec mongodb mongosh --eval 'db.devices.find({}, {name: 1, _id: 1}).toArray()'
```

Then, insert sample test data (replace `ObjectId("...")` with actual device IDs obtained from the previous step):

```bash
docker-compose exec mongodb mongosh --eval 'db.test_results.insertMany([
  { device_id: ObjectId("DEVICE_A_ID"), test_name: "Boot Sequence", status: "pass", reason: "All checks passed", log_data: { startup_time: "2s", firmware_version: "1.0.0" } },
  { device_id: ObjectId("DEVICE_A_ID"), test_name: "Connectivity Test", status: "fail", reason: "Failed to connect to gateway", fix_suggestions: "Check network cable, restart gateway", log_data: { ping_result: "timeout" } },
  { device_id: ObjectId("DEVICE_B_ID"), test_name: "Actuator Calibration", status: "pass", reason: "Calibration successful", log_data: { calibration_offset: "0.01" } },
  { device_id: ObjectId("DEVICE_B_ID"), test_name: "Power Consumption", status: "pass", reason: "Within normal limits", log_data: { current_draw: "1.2A" } },
  { device_id: ObjectId("DEVICE_C_ID"), test_name: "Sensor Readout Accuracy", status: "fail", reason: "Readings are out of tolerance", fix_suggestions: "Recalibrate sensor, replace sensor", log_data: { actual: "25", reported: "28" } },
  { device_id: ObjectId("DEVICE_C_ID"), test_name: "Battery Life", status: "pass", reason: "Battery drain as expected", log_data: { hours_remaining: "48" } },
  { device_id: ObjectId("DEVICE_D_ID"), test_name: "Firmware Update", status: "pass", reason: "Update successful", log_data: { old_version: "1.0.0", new_version: "1.0.1" } },
  { device_id: ObjectId("DEVICE_D_ID"), test_name: "System Self-Test", status: "fail", reason: "Memory access error", fix_suggestions: "Run diagnostic on memory, replace faulty RAM", log_data: { error_code: "0xDEADBEEF" } },
  { device_id: ObjectId("DEVICE_E_ID"), test_name: "Temperature Sensor", status: "pass", reason: "Sensor operating normally", log_data: { temp_c: "22.5" } },
  { device_id: ObjectId("DEVICE_F_ID"), test_name: "Motor Function", status: "pass", reason: "Motor responds to commands", log_data: { rpm: "1500" } },
  { device_id: ObjectId("DEVICE_G_ID"), test_name: "Network Latency", status: "fail", reason: "High latency detected", fix_suggestions: "Check network infrastructure, reduce traffic", log_data: { avg_ping_ms: "150" } },
  { device_id: ObjectId("DEVICE_H_ID"), test_name: "Light Sensor Calibration", status: "pass", reason: "Calibration complete", log_data: { lux_reading: "500" } },
  { device_id: ObjectId("DEVICE_I_ID"), test_name: "Valve Actuation", status: "fail", reason: "Valve stuck in open position", fix_suggestions: "Inspect valve mechanism, replace actuator", log_data: { valve_state: "open", desired_state: "closed" } },
  { device_id: ObjectId("DEVICE_J_ID"), test_name: "Data Logging", status: "pass", reason: "Data written to storage successfully", log_data: { file_size_mb: "10" } },
  { device_id: ObjectId("DEVICE_J_ID"), test_name: "Firmware Integrity", status: "fail", reason: "Checksum mismatch", fix_suggestions: "Re-flash firmware, check for corrupted memory", log_data: { expected_checksum: "ABC", actual_checksum: "DEF" } }
]);'
```

## API Endpoints

The backend API is accessible at `http://localhost:5000/api`. Below are some key endpoints.

### Devices

*   **GET /api/devices/**: Get all devices. Supports filtering by `status`, `type`, and `group` query parameters.
    *   Example: `GET /api/devices/?status=active&type=Sensor`
*   **GET /api/devices/{device_id}**: Get a single device by ID.
*   **POST /api/devices/**: Add a new device.
    *   Body: `{ "name": "New Device", "type": "Sensor", "status": "active", "groups": ["new-group"] }`
*   **PUT /api/devices/{device_id}**: Update a device by ID.
    *   Body: `{ "status": "inactive" }`
*   **PUT /api/devices/bulk_status**: Update status for multiple devices.
    *   Body: `{ "device_ids": ["id1", "id2"], "status": "maintenance" }`
*   **DELETE /api/devices/{device_id}**: Delete a device by ID.

### Tests

*   **GET /api/tests/**: Get all test results. Supports filtering by `device_id`, `start_date`, `end_date`, and `search` keyword.
    *   Example: `GET /api/tests/?device_id=123&start_date=2023-01-01T00:00:00Z&search=Boot`
*   **GET /api/tests/{test_id}**: Get a single test result by ID.
*   **POST /api/tests/**: Add a new test result.
    *   Body: `{ "device_id": "DEVICE_ID", "test_name": "New Test", "test_date": "2026-01-20T20:00:00.000Z", "status": "pass", "reason": "", "fix_suggestions": "", "log_data": {} }`
*   **PUT /api/tests/{test_id}**: Update a test result by ID.
*   **DELETE /api/tests/{test_id}**: Delete a test result by ID.
*   **GET /api/tests/summary**: Get a global pass/fail summary of all tests.
*   **GET /api/tests/device/{device_id}/summary**: Get a pass/fail summary for a specific device.
*   **GET /api/tests/top_failure_reasons**: Get the top 5 most common failure reasons.
*   **GET /api/tests/device/{device_id}/recent/{count}**: Get the `count` most recent test results for a device.
*   **GET /api/tests/aggregation_by_test_name**: Get aggregated pass/fail counts by test name.

## Frontend Usage

Once the Docker containers are running, open your web browser and navigate to `http://localhost:5000` to access the frontend application.

From the frontend, you can:

*   Add new devices.
*   Filter devices by status, type, and groups.
*   Click on a device to view its details, including its test summary and recent test results.
*   Upload new test results for a selected device.
*   View a comprehensive test history table with filters for device ID, date range, and keyword search.
*   See global statistics for top failure reasons and test aggregation by name.

## Future Enhancements

*   User Authentication and Authorization.
*   Advanced reporting and data visualization.
*   Integration with CI/CD pipelines for automated test result submission.
*   Archiving/restoring of old test data.
