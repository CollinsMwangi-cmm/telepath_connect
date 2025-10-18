from flask import Blueprint, render_template, request
from ..models import Doctor, HealthCenter
from math import radians, cos, sin, asin, sqrt

doctors_bp = Blueprint("doctors", __name__, template_folder="templates")

@doctors_bp.route("/")
def list_doctors():
    doctors = Doctor.query.all()
    return render_template("doctors/list.html", doctors=doctors)

# simple haversine function for distance calculation
def haversine(lon1, lat1, lon2, lat2):
    # convert decimal degrees to radians
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    km = 6371 * c
    return km

@doctors_bp.route("/nearby")
def nearby():
    # expects ?lat=..&lon=..&radius_km=..
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    radius = request.args.get("radius_km", default=10.0, type=float)
    results = []
    if lat is not None and lon is not None:
        centers = HealthCenter.query.filter(HealthCenter.latitude.isnot(None)).all()
        for c in centers:
            d = haversine(lon, lat, c.longitude, c.latitude)
            if d <= radius:
                results.append((c, d))
        results.sort(key=lambda x: x[1])
    return render_template("doctors/nearby.html", results=results, lat=lat, lon=lon, radius=radius)
