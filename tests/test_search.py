import http.client
import json
import socket

from http.server import BaseHTTPRequestHandler

from api.health import handler as vercel_health_handler
from api.jobs import handler as vercel_jobs_handler
from jobfeed.feed import load, search
from jobfeed.server import make_handler


def test_search_filters_and_sorts_newest_first():
    jobs = load("data/jobs.json")
    results = search(jobs, city="bangalore", role_contains="analyst")
    assert results
    assert all(j["city"] == "Bengaluru" for j in results)
    assert all("analyst" in j["title"].lower() for j in results)
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)


def test_search_fresher_only_flag():
    jobs = [
        {"company": "A", "title": "Data Analyst", "city": "Pune", "experience": "0-2 yrs", "posted_on": "2026-11-01"},
        {"company": "B", "title": "Senior Analyst", "city": "Pune", "experience": "3-5 years", "posted_on": "2026-11-10"},
    ]
    assert len(search(jobs, city="pune", role_contains="analyst", fresher_only=True)) == 1
    all_res = search(jobs, city="pune", role_contains="analyst", fresher_only=False)
    assert [j["company"] for j in all_res] == ["B", "A"]


def _get(handler_cls, path):
    server_sock, client_sock = socket.socketpair()
    try:
        client_sock.sendall(f"GET {path} HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n".encode())
        handler_cls(server_sock, ("127.0.0.1", 0), None)
        server_sock.close()
        resp = http.client.HTTPResponse(client_sock)
        resp.begin()
        return resp.status, json.loads(resp.read().decode("utf-8"))
    finally:
        server_sock.close()
        client_sock.close()


def test_http_get_jobs_endpoint():
    handler_cls = make_handler(load("data/jobs.json"))
    status, data = _get(handler_cls, "/jobs?city=Pune&q=analyst")
    assert status == 200
    assert data
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)

    status_404, err = _get(handler_cls, "/unknown")
    assert status_404 == 404
    assert "error" in err


def test_vercel_handlers():
    assert issubclass(vercel_jobs_handler, BaseHTTPRequestHandler)
    assert issubclass(vercel_health_handler, BaseHTTPRequestHandler)

    status, data = _get(vercel_jobs_handler, "/api/jobs?city=Pune&q=analyst")
    assert status == 200
    assert [j["id"] for j in data] == ["J156"]

    h_status, h_data = _get(vercel_health_handler, "/api/health")
    assert h_status == 200
    assert h_data == {"status": "ok"}
