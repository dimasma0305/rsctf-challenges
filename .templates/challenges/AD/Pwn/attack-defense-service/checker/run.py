"""Check the team's banner and round proof through the RSCTF checker contract."""

import hmac
import re
import secrets
from http.client import HTTPConnection, HTTPException

from lib import AdContext, Mumble, Offline, checker, run_ad_checker


def read_endpoint(ctx: AdContext, path: str, limit: int) -> bytes:
    connection = HTTPConnection(ctx.target_ip, ctx.target_port, timeout=2)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        if response.status != 200:
            raise Mumble("the service did not return HTTP 200")
        return response.read(limit)
    except (OSError, HTTPException) as error:
        raise Offline("the service did not provide a complete response") from error
    finally:
        connection.close()


@checker
def banner(ctx: AdContext) -> None:
    if not 0 < len(read_endpoint(ctx, "/", 129)) <= 128:
        raise Mumble("the banner is empty or too large")


@checker
def round_proof(ctx: AdContext) -> None:
    flag = ctx.flag.encode("ascii")
    if not re.fullmatch(rb"flag\{[A-Za-z0-9_-]{32}\}", flag):
        raise ValueError("invalid round flag format")
    nonce = secrets.token_bytes(16)
    expected = hmac.digest(flag, nonce, "sha256").hex().encode("ascii")
    if not hmac.compare_digest(read_endpoint(ctx, "/proof/" + nonce.hex(), 65), expected):
        raise Mumble("the service did not prove the current round flag")


if __name__ == "__main__":
    raise SystemExit(run_ad_checker())
