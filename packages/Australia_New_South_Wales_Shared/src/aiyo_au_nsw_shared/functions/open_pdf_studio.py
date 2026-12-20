import json
import subprocess
from contextlib import contextmanager
from pathlib import Path
from urllib.request import Request, urlopen

from aiyo_all_countries_shared.drawing import DrawingError, Publication


class Chrome:
    def __init__(
        self,
        binary="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        paper_mm=(841, 594),
    ):
        self.binary = binary
        self.paper_mm = paper_mm

    def render(self, sources, output):
        html = output.with_suffix(".html")
        html.write_text(
            f'<meta charset="utf-8"><style>@page{{size:{self.paper_mm[0]}mm {self.paper_mm[1]}mm;margin:0}}' + 'body{margin:0}svg{display:block;break-before:page}svg:first-child{break-before:auto}</style><body>'
            + "".join(p.read_text() for p in sources)
        )
        try:
            subprocess.run(
                [
                    self.binary,
                    "--headless",
                    "--no-first-run",
                    "--disable-background-networking",
                    "--user-data-dir=" + str(output.parent / "profile"),
                    "--no-pdf-header-footer",
                    "--print-to-pdf=" + str(output),
                    html.as_uri(),
                ],
                check=True,
                timeout=90,
                capture_output=True,
            )
        except (OSError, subprocess.SubprocessError) as e:
            raise DrawingError("Chrome vector print failed") from e


class Studio:
    def _call(self, name, **args):
        req = Request(
            "http://127.0.0.1:9223/mcp",
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {"name": "app_" + name, "arguments": args},
                }
            ).encode(),
            {"Content-Type": "application/json"},
        )
        try:
            with urlopen(req, timeout=90) as r:
                result = json.load(r)["result"]
            data = json.loads(result["content"][0]["text"])
            if result.get("isError") or not data.get("ok"):
                raise DrawingError(f"Studio failed at {name}")
            return data
        except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
            raise DrawingError(f"Studio unavailable or invalid reply at {name}") from e

    def _active(self, path):
        return next(
            (
                t["index"]
                for t in self._call("list_tabs")["tabs"]
                if t["active"]
                and not t["modified"]
                and t["filePath"]
                and Path(t["filePath"]).resolve() == path.resolve()
            ),
            None,
        )

    @contextmanager
    def _tab(self, path):
        if any(
            t["filePath"] and Path(t["filePath"]).resolve() == path.resolve()
            for t in self._call("list_tabs")["tabs"]
        ):
            raise DrawingError("Source already open")
        self._call("open_pdf", path=str(path))
        if self._active(path) is None:
            raise DrawingError("Unexpected active document")
        try:
            yield
        finally:
            i = self._active(path)
            if i is not None:
                self._call("close_tab", index=i)

    def publish(self, source, output):
        if output.exists():
            raise DrawingError("Refusing to replace PDF")
        with self._tab(source):
            data = self._call(
                "print_to_pdf",
                path=str(output),
                paper="page",
                orientation="auto",
                scaling="actual",
                pages="all",
                content="document-and-markups",
            )
            if not data.get("uniform") or data.get("scale_percent") != 100:
                raise DrawingError("Unexpected print settings")
            return Publication(
                data["pages"],
                "Open PDF Studio desktop MCP",
                tuple(map(str, data["warnings"])),
            )

    def inspect(self, source):
        with self._tab(source):
            doc = self._call("locations", action="list")["documentId"]
            report = self._call("print_preflight", action="inspect", documentId=doc)[
                "report"
            ]
            return tuple(
                str(f.get("severity", "?"))
                + " / "
                + str(f.get("message", f.get("code", "review")))
                for f in report["findings"]
            )
