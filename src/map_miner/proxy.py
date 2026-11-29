"""
Proxy management and Tor network integration for map-miner.
"""

import asyncio
import logging
import socket
import threading
import time
from collections.abc import Sequence
from typing import Any, cast

from playwright.async_api import ProxySettings

logger = logging.getLogger(__name__)

type _ProxyInput = (
    ProxySettings
    | dict[str, Any]
    | Sequence[ProxySettings | dict[str, Any] | Any]
    | str
    | Sequence[str]
    | None
)

DEFAULT_PROXY_BYPASS = "maps.gstatic.com,*.gstatic.com,fonts.googleapis.com,fonts.gstatic.com,apis.google.com,ssl.gstatic.com"
DEFAULT_TOR_RENEW_COOLDOWN: float = 15.0

_last_tor_renew_time: float = 0.0
_tor_renew_lock: threading.Lock = threading.Lock()


def renew_tor_circuit_control(
    host: str = "127.0.0.1",
    port: int = 9051,
    password: str = "",
    min_cooldown: float = DEFAULT_TOR_RENEW_COOLDOWN,
) -> bool:
    """Sends SIGNAL NEWNYM to Tor ControlPort to request a fresh circuit.

    Respects min_cooldown between successive renewal attempts to avoid
    spamming Tor daemon and circuit renewal storms.

    Args:
        host (str): Tor ControlPort host.
        port (int): Tor ControlPort port.
        password (str): ControlPort authentication password.
        min_cooldown (float): Minimum seconds required between renewals.

    Returns:
        bool: True if authenticated and SIGNAL NEWNYM accepted (250 OK) or within cooldown, False otherwise.
    """
    global _last_tor_renew_time

    auth_cmd = f'AUTHENTICATE "{password}"\r\n'.encode("ascii")
    signal_cmd = b"SIGNAL NEWNYM\r\n"
    # Hold the lock across cooldown check, command and timestamp update so that
    # concurrent callers cannot all pass the cooldown check and send NEWNYM.
    with _tor_renew_lock:
        now = time.monotonic()
        if now - _last_tor_renew_time < min_cooldown:
            logger.debug(
                "Tor circuit renewal skipped: within cooldown (%.1fs < %.1fs).",
                now - _last_tor_renew_time,
                min_cooldown,
            )
            return True

        try:
            with socket.create_connection((host, port), timeout=2.0) as s:
                s.sendall(auth_cmd)
                resp = s.recv(1024).decode("ascii", errors="ignore")
                if not resp.startswith("250"):
                    logger.debug(
                        "Tor ControlPort AUTHENTICATE failed: %s", resp.strip()
                    )
                    return False

                s.sendall(signal_cmd)
                resp = s.recv(1024).decode("ascii", errors="ignore")
                if not resp.startswith("250"):
                    logger.debug(
                        "Tor ControlPort SIGNAL NEWNYM failed: %s", resp.strip()
                    )
                    return False

                try:
                    s.sendall(b"QUIT\r\n")
                except OSError:
                    pass

                _last_tor_renew_time = time.monotonic()

            logger.info("🔄 Tor circuit renewed via ControlPort (%s:%d).", host, port)
            return True
        except (OSError, TimeoutError) as e:
            logger.debug(
                "Could not connect to Tor ControlPort %s:%d: %s", host, port, e
            )
            return False


async def async_renew_tor_circuit_control(
    host: str = "127.0.0.1",
    port: int = 9051,
    password: str = "",
    min_cooldown: float = DEFAULT_TOR_RENEW_COOLDOWN,
) -> bool:
    """Asynchronously sends SIGNAL NEWNYM to Tor ControlPort to request a fresh circuit."""
    return await asyncio.to_thread(
        renew_tor_circuit_control,
        host=host,
        port=port,
        password=password,
        min_cooldown=min_cooldown,
    )


def get_tor_rotating_proxy(
    server: str = "socks5://127.0.0.1:9050",
    bypass: str = DEFAULT_PROXY_BYPASS,
) -> ProxySettings:
    """Generates a Tor SOCKS5 proxy configuration.

    Note: Chromium and Playwright do not support authentication for SOCKS5 proxies
    (Passing username/password causes Chromium to crash or fail connection).
    Circuit renewal is handled via Tor ControlPort (SIGNAL NEWNYM) instead of
    SOCKS auth stream isolation.

    Args:
        server (str): SOCKS5 proxy URL.
        bypass (str): Hosts to bypass proxy.

    Returns:
        ProxySettings: Configured proxy settings dictionary without credentials.
    """
    return {
        "server": server,
        "bypass": bypass,
    }


def _normalize_proxy(proxy: Any) -> ProxySettings | None:
    """Normalizes proxy input into a valid Playwright ProxySettings dict."""
    if isinstance(proxy, dict) and "server" in proxy:
        norm: dict[str, Any] = dict(proxy)
        server_str = str(norm["server"]).strip()
        norm["server"] = server_str
        if "bypass" in norm and norm["bypass"] is not None:
            norm["bypass"] = str(norm["bypass"]).strip()

        # Chromium and Playwright do not support SOCKS authentication.
        # Strip credentials to prevent Playwright/Chromium crashes.
        lower_server = server_str.lower()
        if lower_server.startswith(("socks5://", "socks4://", "socks5h://")) and (
            "username" in norm or "password" in norm
        ):
            logger.warning(
                "SOCKS proxy credentials (%s) are not supported by Chromium/Playwright; removing username/password to avoid crashes.",
                server_str,
            )
            norm.pop("username", None)
            norm.pop("password", None)

        return cast(ProxySettings, norm)
    if isinstance(proxy, str) and proxy.strip():
        return {"server": proxy.strip()}
    return None


class ProxyRotator:
    """
    Manages proxy allocation with round-robin rotation support for single or multiple proxies.
    """

    def __init__(
        self,
        proxy: _ProxyInput = None,
    ) -> None:
        self._proxies: list[ProxySettings] = []
        if proxy is not None:
            if isinstance(proxy, (dict, str)):
                norm = _normalize_proxy(proxy)
                if norm:
                    self._proxies.append(norm)
            elif isinstance(proxy, Sequence):
                for item in proxy:
                    norm = _normalize_proxy(item)
                    if norm:
                        self._proxies.append(norm)
            else:
                logger.warning("Unsupported proxy configuration type: %s", type(proxy))
        self._index: int = 0

    @property
    def total(self) -> int:
        """Total number of valid configured proxies."""
        return len(self._proxies)

    def get(self) -> ProxySettings | None:
        """
        Returns the next proxy configuration using round-robin allocation,
        or None if no proxy is configured.
        """
        if not self._proxies:
            return None
        selected = self._proxies[self._index % len(self._proxies)]
        self._index = (self._index + 1) % len(self._proxies)
        return selected

    def renew(
        self,
        current_proxy: ProxySettings | None = None,
        min_cooldown: float = DEFAULT_TOR_RENEW_COOLDOWN,
    ) -> ProxySettings | None:
        """Renews or rotates proxy.

        If using Tor SOCKS proxy (127.0.0.1:9050 or localhost:9050), attempts ControlPort
        renewal respecting min_cooldown and returns a proxy configuration without
        credentials. Otherwise, advances to the next proxy in the pool.

        Args:
            current_proxy (ProxySettings | None): Currently active proxy.
            min_cooldown (float): Minimum seconds required between Tor circuit renewals.

        Returns:
            ProxySettings | None: The renewed or next proxy configuration.
        """
        is_tor, target = self._resolve_tor_target(current_proxy)
        if is_tor:
            renew_tor_circuit_control(min_cooldown=min_cooldown)
            return self._apply_tor_proxy(target)
        return self._next_non_tor(current_proxy)

    def _resolve_tor_target(
        self, current_proxy: ProxySettings | None
    ) -> tuple[bool, ProxySettings | None]:
        target = current_proxy
        if target is None and self._proxies:
            target = self._proxies[self._index % len(self._proxies)]
        server = target.get("server", "") if target else ""
        is_tor = "127.0.0.1:9050" in server or "localhost:9050" in server
        return is_tor, target

    def _apply_tor_proxy(self, target: ProxySettings | None) -> ProxySettings:
        server = target.get("server", "") if target else ""
        bypass = (target.get("bypass") if target else None) or DEFAULT_PROXY_BYPASS
        new_proxy = get_tor_rotating_proxy(
            server=server or "socks5://127.0.0.1:9050", bypass=bypass
        )
        for idx, p in enumerate(self._proxies):
            p_server = p.get("server", "")
            if "127.0.0.1:9050" in p_server or "localhost:9050" in p_server:
                self._proxies[idx] = new_proxy
                break
        return new_proxy

    def _next_non_tor(
        self, current_proxy: ProxySettings | None
    ) -> ProxySettings | None:
        """Next round-robin proxy, skipping the proxy that was just in use."""
        if current_proxy is None or len(self._proxies) <= 1:
            return self.get()
        current_server = current_proxy.get("server")
        for _ in range(len(self._proxies)):
            candidate = self.get()
            if candidate is not None and candidate.get("server") != current_server:
                return candidate
        return self.get()

    async def async_renew(
        self,
        current_proxy: ProxySettings | None = None,
        min_cooldown: float = DEFAULT_TOR_RENEW_COOLDOWN,
    ) -> ProxySettings | None:
        """Asynchronously renews or rotates proxy.

        Proxy selection and pool mutation run on the event loop; only the blocking
        Tor ControlPort call is offloaded to a worker thread.
        """
        is_tor, target = self._resolve_tor_target(current_proxy)
        if is_tor:
            await asyncio.to_thread(
                renew_tor_circuit_control, min_cooldown=min_cooldown
            )
            return self._apply_tor_proxy(target)
        return self._next_non_tor(current_proxy)


__all__ = [
    "DEFAULT_PROXY_BYPASS",
    "DEFAULT_TOR_RENEW_COOLDOWN",
    "ProxyRotator",
    "_last_tor_renew_time",
    "_normalize_proxy",
    "_tor_renew_lock",
    "async_renew_tor_circuit_control",
    "get_tor_rotating_proxy",
    "renew_tor_circuit_control",
]
