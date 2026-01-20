from flask import Blueprint, request, jsonify
from app.database import db
from app.models.device import Device, PyObjectId # Import Device model and PyObjectId
from bson import json_util, ObjectId
import json

devices_bp = Blueprint("devices", __name__)

@devices_bp.route("/", methods=["GET"])
def get_devices():
    query = {}
    status = request.args.get("status")
    device_type = request.args.get("type")
    group = request.args.get("group")

    if status:
        query["status"] = status
    if device_type:
        query["type"] = device_type
    if group:
        query["groups"] = group

    devices = list(db.devices.find(query))
    return json.loads(json_util.dumps(devices))

@devices_bp.route("/", methods=["POST"])
def add_device():
    try:
        device = Device(**request.json)
        result = db.devices.insert_one(device.dict(by_alias=True))
        return jsonify({"message": "Device added", "id": str(result.inserted_id)}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@devices_bp.route("/bulk_status", methods=["PUT"])
def bulk_update_device_status():
    data = request.json
    if not data or "device_ids" not in data or "status" not in data:
        return jsonify({"error": "Missing required fields (device_ids, status)"}), 400

    device_ids = [ObjectId(id) for id in data["device_ids"] if ObjectId.is_valid(id)]
    if len(device_ids) != len(data["device_ids"]):
        return jsonify({"error": "One or more device IDs are invalid"}), 400

    new_status = data["status"]
    result = db.devices.update_many(
        {"_id": {"$in": device_ids}},
        {"$set": {"status": new_status}}
    )
    return jsonify({"message": f"{result.modified_count} devices updated"}), 200


@devices_bp.route("/<device_id>", methods=["GET"])
def get_device(device_id):
    if not ObjectId.is_valid(device_id):
        return jsonify({"error": "Invalid Device ID"}), 400
    device = db.devices.find_one({"_id": ObjectId(device_id)})
    if not device:
        return jsonify({"error": "Device not found"}), 404
    return json.loads(json_util.dumps(device))

@devices_bp.route("/<device_id>", methods=["PUT"])
def update_device(device_id):
    if not ObjectId.is_valid(device_id):
        return jsonify({"error": "Invalid Device ID"}), 400
    try:
        device = Device(**request.json)
        result = db.devices.update_one({"_id": ObjectId(device_id)}, {"$set": device.dict(by_alias=True, exclude_unset=True)})
        if result.matched_count == 0:
            return jsonify({"error": "Device not found"}), 404
        return jsonify({"message": "Device updated"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@devices_bp.route("/<device_id>", methods=["DELETE"])
def delete_device(device_id):
    if not ObjectId.is_valid(device_id):
        return jsonify({"error": "Invalid Device ID"}), 400
    result = db.devices.delete_one({"_id": ObjectId(device_id)})
    if result.deleted_count == 0:
        return jsonify({"error": "Device not found"}), 404
    return jsonify({"message": "Device deleted"}), 200
