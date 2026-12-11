"""Verified Composio Connect MCP client for official Facebook Pages OAuth operations.

Speaks the live Composio Connect Streamable HTTP / SSE JSON-RPC protocol:
  Endpoint: https://connect.composio.dev/mcp
  Auth:     x-consumer-api-key: <COMPOSIO_API_KEY>
  Tools:    COMPOSIO_MULTI_EXECUTE_TOOL ->
              - FACEBOOK_LIST_MANAGED_PAGES
              - FACEBOOK_GET_PAGE_POSTS
              - FACEBOOK_CREATE_PHOTO_POST
              - FACEBOOK_CREATE_POST
              - FACEBOOK_GET_COMMENTS
              - FACEBOOK_CREATE_COMMENT

Security:
  - Never prints or persists any API keys or ephemeral Page access tokens.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import requests

from config import get_logger

logger = get_logger("composio_client")

REQUEST_TIMEOUT = 35


class ComposioClient:
    def __init__(
        self,
        mcp_url: str | None = None,
        api_key: str | None = None,
        page_id: str | None = None,
    ) -> None:
        self.mcp_url = (mcp_url or os.getenv("COMPOSIO_MCP_URL", "https://connect.composio.dev/mcp")).strip()
        self.api_key = (api_key or os.getenv("COMPOSIO_API_KEY", "")).strip()
        self.page_id = (page_id or os.getenv("META_PAGE_ID", "")).strip()
        self._req_id = 0

    @property
    def is_configured(self) -> bool:
        return bool(self.mcp_url and self.api_key)

    def _call_mcp(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        self._req_id += 1
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "x-consumer-api-key": self.api_key,
        }
        payload = {
            "jsonrpc": "2.0",
            "id": self._req_id,
            "method": method,
            "params": params,
        }
        resp = requests.post(self.mcp_url, headers=headers, json=payload, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()

        ct = (resp.headers.get("Content-Type") or "").lower()
        body = resp.text.strip()
        parsed: dict[str, Any] | None = None
        if "text/event-stream" in ct or body.startswith("event:") or body.startswith("data:") or body.startswith(":"):
            for line in body.splitlines():
                if line.startswith("data:"):
                    chunk = line[5:].strip()
                    if chunk:
                        try:
                            parsed = json.loads(chunk)
                        except Exception:
                            pass
        else:
            parsed = resp.json()

        if not parsed:
            raise RuntimeError("Empty response received from Composio MCP server.")
        if "error" in parsed:
            raise RuntimeError(f"Composio MCP JSON-RPC error: {parsed['error']}")
        return parsed

    def execute_tool(self, tool_slug: str, arguments: dict[str, Any], thought: str = "") -> dict[str, Any]:
        """Execute one Facebook toolkit action via COMPOSIO_MULTI_EXECUTE_TOOL."""
        res = self._call_mcp(
            "tools/call",
            {
                "name": "COMPOSIO_MULTI_EXECUTE_TOOL",
                "arguments": {
                    "tools": [{"tool_slug": tool_slug, "arguments": arguments}],
                    "thought": thought or f"Execute {tool_slug} for ACU PharmaceutX Hub.",
                },
            },
        )
        content = (res.get("result") or {}).get("content") or []
        if not content:
            raise RuntimeError(f"No content returned from {tool_slug}.")
        outer = json.loads(content[0].get("text", "{}"))
        if not outer.get("successful"):
            raise RuntimeError(f"Composio execution failed for {tool_slug}: {outer.get('error')}")
        results = (outer.get("data") or {}).get("results") or []
        if not results:
            raise RuntimeError(f"Empty results list for {tool_slug}.")
        inner = results[0].get("response") or {}
        if not inner.get("successful"):
            raise RuntimeError(f"Facebook action {tool_slug} failed: {inner.get('error')}")
        return inner.get("data") or {}

    def list_managed_pages(self, include_token: bool = False) -> list[dict[str, Any]]:
        fields = "id,name,category,tasks,link,access_token" if include_token else "id,name,category,tasks,link"
        data = self.execute_tool(
            "FACEBOOK_LIST_MANAGED_PAGES",
            {"fields": fields, "limit": 25},
            thought="List Facebook Pages managed by the authenticated ACU PharmaceutX Hub connection.",
        )
        return list(data.get("data") or [])

    def resolve_page_id(self) -> str:
        if self.page_id:
            return self.page_id
        pages = self.list_managed_pages(include_token=False)
        for p in pages:
            if "pharmaceutx" in (p.get("name") or "").lower():
                self.page_id = str(p["id"])
                return self.page_id
        if pages:
            self.page_id = str(pages[0]["id"])
            return self.page_id
        raise RuntimeError("No managed Facebook Pages found on the connected Composio account.")

    def _get_ephemeral_page_token(self, target_page_id: str) -> str:
        """Retrieve a short-lived Page token strictly in memory for binary photo upload."""
        pages = self.list_managed_pages(include_token=True)
        for p in pages:
            if str(p.get("id")) == str(target_page_id) and p.get("access_token"):
                return str(p["access_token"])
        return ""

    def publish_photo_post(
        self,
        caption: str,
        image_path: Path | None,
        link_url: str = "",
    ) -> str:
        """Publish a Facebook Page photo post (multipart via Composio OAuth token, or public URL)."""
        pid = self.resolve_page_id()
        public_base = os.getenv("PUBLIC_IMAGE_BASE_URL", "").strip().rstrip("/")

        # Path A: Public image URL directly through FACEBOOK_CREATE_PHOTO_POST
        if image_path and image_path.exists() and public_base:
            img_url = f"{public_base}/{image_path.name}"
            data = self.execute_tool(
                "FACEBOOK_CREATE_PHOTO_POST",
                {"page_id": pid, "url": img_url, "message": caption, "published": True},
                thought="Publish approved editorial PNG photo post to ACU PharmaceutX Hub Facebook Page.",
            )
            return str(data.get("post_id") or data.get("id") or "")

        # Path B: Local PNG binary uploaded directly to official Meta Graph API /photos
        # authenticated with the Composio OAuth Page-scoped token kept strictly in RAM.
        if image_path and image_path.exists():
            page_token = self._get_ephemeral_page_token(pid)
            if page_token:
                version = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
                graph_url = f"https://graph.facebook.com/{version}/{pid}/photos"
                mime = "image/jpeg" if image_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
                with image_path.open("rb") as img_fh:
                    resp = requests.post(
                        graph_url,
                        data={"caption": caption, "published": "true", "access_token": page_token},
                        files={"source": (image_path.name, img_fh, mime)},
                        timeout=REQUEST_TIMEOUT,
                    )
                resp.raise_for_status()
                body = resp.json()
                return str(body.get("post_id") or body.get("id") or "")

        # Path C: Fallback text/link Page post via FACEBOOK_CREATE_POST
        args: dict[str, Any] = {"page_id": pid, "message": caption, "published": True}
        if link_url:
            args["link"] = link_url
        data = self.execute_tool(
            "FACEBOOK_CREATE_POST",
            args,
            thought="Publish approved post to ACU PharmaceutX Hub Facebook Page.",
        )
        return str(data.get("post_id") or data.get("id") or "")

    def publish_multi_photo_post(self, caption: str, image_paths: list[Path]) -> dict[str, Any]:
        """Publish a multi-photo Facebook Page post via official Meta Graph API (Composio OAuth token in RAM)."""
        pid = self.resolve_page_id()
        page_token = self._get_ephemeral_page_token(pid)
        if not page_token:
            raise RuntimeError("Could not obtain ephemeral Page OAuth token from Composio.")
        version = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
        media_ids: list[str] = []
        for idx, img_path in enumerate(image_paths, start=1):
            if not img_path.exists():
                raise FileNotFoundError(f"Slide {idx} not found: {img_path}")
            mime = "image/jpeg" if img_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
            with img_path.open("rb") as fh:
                resp = requests.post(
                    f"https://graph.facebook.com/{version}/{pid}/photos",
                    data={"published": "false", "access_token": page_token},
                    files={"source": (img_path.name, fh, mime)},
                    timeout=60,
                )
            if not resp.ok:
                raise RuntimeError(f"Failed uploading slide {idx} ({img_path.name}): {resp.status_code} {resp.text}")
            mid = str(resp.json().get("id") or "")
            if not mid:
                raise RuntimeError(f"No media id returned for slide {idx} ({img_path.name}).")
            media_ids.append(mid)

        feed_data: dict[str, Any] = {"message": caption, "access_token": page_token}
        for i, mid in enumerate(media_ids):
            feed_data[f"attached_media[{i}]"] = json.dumps({"media_fbid": mid})

        feed_resp = requests.post(
            f"https://graph.facebook.com/{version}/{pid}/feed",
            data=feed_data,
            timeout=60,
        )
        if not feed_resp.ok:
            raise RuntimeError(f"Failed publishing multi-photo feed post: {feed_resp.status_code} {feed_resp.text}")
        post_id = str(feed_resp.json().get("id") or "")

        permalink = ""
        if post_id:
            chk = requests.get(
                f"https://graph.facebook.com/{version}/{post_id}",
                params={"fields": "id,permalink_url", "access_token": page_token},
                timeout=REQUEST_TIMEOUT,
            )
            if chk.ok:
                permalink = str(chk.json().get("permalink_url") or "")
        return {"post_id": post_id, "permalink_url": permalink, "media_ids": media_ids}

    def update_page_profile_picture(self, image_path: Path) -> dict[str, Any]:
        """Update Facebook Page profile picture via official Meta Graph API /{page_id}/picture."""
        pid = self.resolve_page_id()
        page_token = self._get_ephemeral_page_token(pid)
        if not page_token:
            raise RuntimeError("Could not obtain ephemeral Page OAuth token from Composio.")
        version = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
        mime = "image/jpeg" if image_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        with image_path.open("rb") as fh:
            resp = requests.post(
                f"https://graph.facebook.com/{version}/{pid}/picture",
                data={"access_token": page_token},
                files={"source": (image_path.name, fh, mime)},
                timeout=60,
            )
        return {"status_code": resp.status_code, "ok": resp.ok, "body": resp.json() if resp.content else {}}

    def update_page_cover_photo(self, image_path: Path) -> dict[str, Any]:
        """Update Facebook Page cover photo via official Meta Graph API (unpublished upload + Page cover update)."""
        pid = self.resolve_page_id()
        page_token = self._get_ephemeral_page_token(pid)
        if not page_token:
            raise RuntimeError("Could not obtain ephemeral Page OAuth token from Composio.")
        version = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
        mime = "image/jpeg" if image_path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        with image_path.open("rb") as fh:
            up = requests.post(
                f"https://graph.facebook.com/{version}/{pid}/photos",
                data={"published": "false", "no_story": "true", "access_token": page_token},
                files={"source": (image_path.name, fh, mime)},
                timeout=60,
            )
        if not up.ok:
            return {"step": "upload_photo", "status_code": up.status_code, "ok": False, "body": up.json() if up.content else {}}
        photo_id = str(up.json().get("id") or "")
        upd = requests.post(
            f"https://graph.facebook.com/{version}/{pid}",
            data={
                "cover": photo_id,
                "offset_y": "50",
                "no_feed_story": "true",
                "access_token": page_token,
            },
            timeout=60,
        )
        return {
            "step": "set_cover",
            "photo_id": photo_id,
            "status_code": upd.status_code,
            "ok": upd.ok,
            "body": upd.json() if upd.content else {},
        }

    def delete_post(self, post_id: str) -> dict[str, Any]:
        """Delete a Page post via official Meta Graph API (e.g., to replace a lower-res draft with HD)."""
        pid = self.resolve_page_id()
        page_token = self._get_ephemeral_page_token(pid)
        if not page_token:
            raise RuntimeError("Could not obtain ephemeral Page OAuth token from Composio.")
        version = os.getenv("META_GRAPH_API_VERSION", "v21.0").strip()
        resp = requests.delete(
            f"https://graph.facebook.com/{version}/{post_id}",
            params={"access_token": page_token},
            timeout=REQUEST_TIMEOUT,
        )
        return {"post_id": post_id, "status_code": resp.status_code, "ok": resp.ok, "body": resp.json() if resp.content else {}}

    def get_post_comments(self, fb_post_id: str, limit: int = 25) -> list[dict[str, Any]]:
        pid = self.resolve_page_id()
        object_id = fb_post_id if "_" in fb_post_id else f"{pid}_{fb_post_id}"
        data = self.execute_tool(
            "FACEBOOK_GET_COMMENTS",
            {
                "object_id": object_id,
                "page_id": pid,
                "limit": limit,
                "fields": "id,message,created_time,from",
            },
            thought="Read comments on published ACU PharmaceutX Hub Facebook post.",
        )
        return list(data.get("data") or [])

    def reply_to_comment(self, comment_id: str, reply_text: str) -> str:
        pid = self.resolve_page_id()
        data = self.execute_tool(
            "FACEBOOK_CREATE_COMMENT",
            {"object_id": comment_id, "page_id": pid, "message": reply_text},
            thought="Post verified safe reply to follower comment on ACU PharmaceutX Hub Facebook Page.",
        )
        return str(data.get("id") or "replied")
