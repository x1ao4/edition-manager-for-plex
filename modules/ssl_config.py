import urllib3

_verify_ssl = True


def set_verify_ssl(enabled: bool) -> None:
    global _verify_ssl
    _verify_ssl = bool(enabled)
    if not _verify_ssl:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_verify_ssl() -> bool:
    return _verify_ssl
