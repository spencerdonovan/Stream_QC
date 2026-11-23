# Generic API fetch with retry logic
import requests
import time


HTTP_STATUS_DETAILS = {
    400: ("Bad Request", "the API could not understand the request."),
    401: ("Unauthorized", "authentication credentials are missing or invalid."),
    403: ("Forbidden", "the server understands the request but refuses to authorize it."),
    404: ("Not Found", "the requested API resource does not exist."),
    408: ("Request Timeout", "the server timed out while waiting for the request."),
    429: ("Too Many Requests", "the API rate limit has been exceeded."),
    500: ("Internal Server Error", "the server encountered an unexpected problem."),
    502: ("Bad Gateway", "the server received an invalid response from an upstream server."),
    503: (
        "Service Unavailable",
        "the backend server hosting the API is temporarily unable to process requests.",
    ),
    504: ("Gateway Timeout", "an upstream server did not respond in time."),
}


def format_http_error(status_code):
    """Return separate title and detail strings for an HTTP status code."""
    title, detail = HTTP_STATUS_DETAILS.get(
        status_code,
        ("HTTP Error", f"the server returned HTTP status code {status_code}."),
    )

    return (
        f"API Error {status_code} ({title})",
        f"{title}: {detail}",
    )


def fetch_json(url, timeout=15, retries=3, backoff=1.5):
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(url, timeout=timeout)

            if r.status_code == 200:
                return r.json()

            error_title, error_detail = format_http_error(r.status_code)
            print(f"{error_title} -> {url}")
            print(error_detail)

        except requests.Timeout:
            print(f"Request timed out (attempt {attempt}/{retries})")

        except requests.ConnectionError as e:
            print(f"Connection error (attempt {attempt}/{retries}): {e}")

        except requests.RequestException as e:
            print(f"Request failed (attempt {attempt}/{retries}): {e}")

        if attempt < retries:
            sleep_time = backoff ** attempt
            print(f"Retrying in {sleep_time:.1f} seconds...")
            time.sleep(sleep_time)

    print(f"Failed to fetch after {retries} attempts -> {url}")
    return None
