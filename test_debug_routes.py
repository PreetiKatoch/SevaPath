"""Debug script to check routes"""
from src.main import app

print("\n=== ALL ROUTES ===")
for route in app.routes:
    if hasattr(route, 'path'):
        print(f"{route.path} -> {route.methods if hasattr(route, 'methods') else 'N/A'}")

print("\n=== ADMIN CAUSES ROUTES ===")
for route in app.routes:
    if hasattr(route, 'path') and 'cause' in route.path.lower():
        print(f"{route.path}")
