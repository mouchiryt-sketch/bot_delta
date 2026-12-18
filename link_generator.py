#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import hashlib
import random
import time
import sys
import requests

API = "https://api.platoboost.net"
UA = "Platoboost Python Client/1.0"
SERVICES = {"android": 6, "ios": 8}


def get_auth_link(service=6, hwid=None):
    if hwid is None:
        hwid = hashlib.sha256(
            str(random.randint(0, 2 ** 32)).encode()
        ).hexdigest()

    response = requests.post(
        f"{API}/public/start",
        json={"service": service, "identifier": hwid},
        timeout=15,
        headers={"User-Agent": UA, "Content-Type": "application/json"},
    )
    response.raise_for_status()
    data = response.json()

    if data.get("success"):
        return data["data"]["url"]
    raise RuntimeError(data.get("message", "Unknown API error"))

