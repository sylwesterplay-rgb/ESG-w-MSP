"""Non-production API boundary for ESG360 Online Studio.

This file deliberately exposes only a health endpoint. Conversion is not enabled
until a Python-capable deployment, authentication, private storage and the
official EFRAG converter are configured.
"""

from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/api/health")
def health():
    return jsonify(
        {
            "service": "esg360-efrag-online-studio",
            "status": "scaffold",
            "production": False,
            "conversion_enabled": False,
        }
    )


@app.post("/api/projects/<project_id>/convert")
def conversion_not_enabled(project_id: str):
    return (
        jsonify(
            {
                "error": "conversion_not_enabled",
                "project_id": project_id,
                "message": "The EFRAG conversion worker is not deployed.",
            }
        ),
        503,
    )


if __name__ == "__main__":
    app.run()
