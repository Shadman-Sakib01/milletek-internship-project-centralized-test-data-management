from flask import Blueprint, request, jsonify
from app.database import db
from app.models.test_data import TestData, PyObjectId # Import TestData model and PyObjectId
from bson import json_util, ObjectId
import json
from datetime import datetime

tests_bp = Blueprint("tests", __name__)

@tests_bp.route("/", methods=["GET"])
def get_tests():
    query = {}
    device_id = request.args.get("device_id")
    start_date_str = request.args.get("start_date")
    end_date_str = request.args.get("end_date")
    search_keyword = request.args.get("search")
    
    if device_id:
        if not ObjectId.is_valid(device_id):
            return jsonify({"error": "Invalid Device ID"}), 400
        query["device_id"] = ObjectId(device_id)

    if start_date_str or end_date_str:
        query["test_date"] = {}
        if start_date_str:
            try:
                query["test_date"]["$gte"] = datetime.fromisoformat(start_date_str)
            except ValueError:
                return jsonify({"error": "Invalid start_date format. Use YYYY-MM-DDTHH:MM:SS"}), 400
        if end_date_str:
            try:
                query["test_date"]["$lte"] = datetime.fromisoformat(end_date_str)
            except ValueError:
                return jsonify({"error": "Invalid end_date format. Use YYYY-MM-DDTHH:MM:SS"}), 400

    if search_keyword:
        query["$or"] = [
            {"test_name": {"$regex": search_keyword, "$options": "i"}},
            {"reason": {"$regex": search_keyword, "$options": "i"}}
        ]

    tests = list(db.test_results.find(query).sort("test_date", -1))
    return json.loads(json_util.dumps(tests))

@tests_bp.route("/<test_id>", methods=["GET"])
def get_test(test_id):
    if not ObjectId.is_valid(test_id):
        return jsonify({"error": "Invalid Test ID"}), 400
    test = db.test_results.find_one({"_id": ObjectId(test_id)})
    if not test:
        return jsonify({"error": "Test not found"}), 404
    return json.loads(json_util.dumps(test))

@tests_bp.route("/", methods=["POST"])
def add_test():
    try:
        test_data = TestData(**request.json)
        # Ensure device exists before adding test data
        device = db.devices.find_one({"_id": test_data.device_id})
        if not device:
            return jsonify({"error": "Device not found"}), 404

        result = db.test_results.insert_one(test_data.dict(by_alias=True))
        return jsonify({"message": "Test result recorded", "id": str(result.inserted_id)}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@tests_bp.route("/<test_id>", methods=["PUT"])
def update_test(test_id):
    if not ObjectId.is_valid(test_id):
        return jsonify({"error": "Invalid Test ID"}), 400
    try:
        test_data = TestData(**request.json)
        # Ensure device exists if device_id is updated
        if test_data.device_id:
            device = db.devices.find_one({"_id": test_data.device_id})
            if not device:
                return jsonify({"error": "Device not found"}), 404

        result = db.test_results.update_one({"_id": ObjectId(test_id)}, {"$set": test_data.dict(by_alias=True, exclude_unset=True)})
        if result.matched_count == 0:
            return jsonify({"error": "Test not found"}), 404
        return jsonify({"message": "Test updated"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@tests_bp.route("/<test_id>", methods=["DELETE"])
def delete_test(test_id):
    if not ObjectId.is_valid(test_id):
        return jsonify({"error": "Invalid Test ID"}), 400
    result = db.test_results.delete_one({"_id": ObjectId(test_id)})
    if result.deleted_count == 0:
        return jsonify({"error": "Test not found"}), 404
    return jsonify({"message": "Test deleted"}), 200

@tests_bp.route("/summary", methods=["GET"])
def get_summary():
    pipeline = [
        {"$group": {
            "_id": "$status",
            "count": {"$sum": 1}
        }}
    ]
    summary = list(db.test_results.aggregate(pipeline))
    return jsonify(summary)

@tests_bp.route("/device/<device_id>/summary", methods=["GET"])
def get_device_test_summary(device_id):
    if not ObjectId.is_valid(device_id):
        return jsonify({"error": "Invalid Device ID"}), 400
    
    pipeline = [
        {"$match": {"device_id": ObjectId(device_id)}},
        {"$group": {
            "_id": "$status",
            "count": {"$sum": 1}
        }}
    ]
    summary = list(db.test_results.aggregate(pipeline))
    return jsonify(summary)

@tests_bp.route("/top_failure_reasons", methods=["GET"])
def get_top_failure_reasons():
    pipeline = [
        {"$match": {"status": "fail", "reason": {"$ne": None}}},
        {"$group": {
            "_id": "$reason",
            "count": {"$sum": 1}
        }},
        {"$sort": {"count": -1}},
        {"$limit": 5} # Top 5 reasons
    ]
    reasons = list(db.test_results.aggregate(pipeline))
    return jsonify(reasons)

@tests_bp.route("/device/<device_id>/recent/<int:count>", methods=["GET"])
def get_recent_device_tests(device_id, count):
    if not ObjectId.is_valid(device_id):
        return jsonify({"error": "Invalid Device ID"}), 400
    
    tests = list(db.test_results.find({"device_id": ObjectId(device_id)}).sort("test_date", -1).limit(count))
    return json.loads(json_util.dumps(tests))

@tests_bp.route("/aggregation_by_test_name", methods=["GET"])
def get_aggregation_by_test_name():
    pipeline = [
        {"$group": {
            "_id": "$test_name",
            "total_runs": {"$sum": 1},
            "passed_runs": {"$sum": {"$cond": [{"test_name": "pass"}, 1, 0]}},
            "failed_runs": {"$sum": {"$cond": [{"test_name": "fail"}, 1, 0]}}
        }}
    ]
    aggregation = list(db.test_results.aggregate(pipeline))
    return json.loads(json_util.dumps(aggregation))
