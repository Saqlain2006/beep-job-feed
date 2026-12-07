from jobfeed.feed import load, search
from server import route_request


def test_search_filters_and_sorts_newest_first():
    jobs = [
        {
            "id": "1",
            "title": "Data Analyst",
            "company": "Acme",
            "city": "pune",
            "experience": "0-2 yrs",
            "posted_on": "2026-11-01",
            "url": "https://x/1",
        },
        {
            "id": "2",
            "title": "Business Analyst",
            "company": "Beta",
            "city": "PUNE",
            "experience": "1-3 years",
            "posted_on": "2026-11-15",
            "url": "https://x/2",
        },
        {
            "id": "3",
            "title": "Senior Data Analyst",
            "company": "Gamma",
            "city": "Pune",
            "experience": "3-5 years",
            "posted_on": "2026-11-20",
            "url": "https://x/3",
        },
        {
            "id": "4",
            "title": "Data Analyst",
            "company": "Delta",
            "city": "bangalore",
            "experience": "Fresher",
            "posted_on": "2026-11-18",
            "url": "https://x/4",
        },
    ]

    pune_fresher = search(jobs, city="Pune", role_contains="analyst", fresher_only=True)
    assert [j["id"] for j in pune_fresher] == ["2", "1"]

    all_pune = search(jobs, city="Pune", role_contains="analyst", fresher_only=False)
    assert [j["id"] for j in all_pune] == ["3", "2", "1"]

    bengaluru = search(jobs, city="bangalore", fresher_only=True)
    assert len(bengaluru) == 1
    assert bengaluru[0]["city"] == "Bengaluru"


def test_get_jobs_endpoint():
    status, data = route_request("/jobs?city=Pune&q=analyst")
    assert status == 200
    assert len(data) > 0
    assert all(j["city"] == "Pune" for j in data)
    assert all("analyst" in j["title"].lower() for j in data)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)

    not_found_status, _ = route_request("/unknown")
    assert not_found_status == 404


def test_search_on_dataset_has_no_duplicates():
    jobs = load("data/jobs.json")
    results = search(jobs)
    assert len(results) > 0
    keys = [(j["company"].strip().lower(), j["title"].strip().lower(), j["city"].lower()) for j in results]
    assert len(keys) == len(set(keys))
