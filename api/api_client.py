import requests

from utils.config import API_BASE_URL, HTTP_TIMEOUT


class ApiClient:
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}/{path.lstrip('/')}"
        return self.session.request(method, url, timeout=HTTP_TIMEOUT, **kwargs)

    def get(self, path: str) -> requests.Response:
        return self._request("GET", path)

    def post(self, path: str, payload: dict) -> requests.Response:
        return self._request("POST", path, json=payload)

    def delete(self, path: str) -> requests.Response:
        return self._request("DELETE", path)

    def close(self) -> None:
        self.session.close()
