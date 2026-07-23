#!/usr/bin/env python3
# townsquare Render + 送花/砸蛋一键安装脚本

from __future__ import annotations
import base64
import datetime
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path.cwd()
PLAYER = ROOT / "src/components/Player.vue"
SESSION = ROOT / "src/store/modules/session.js"
SOCKET = ROOT / "src/store/socket.js"
REACTIONS = ROOT / "src/reactions.js"
SERVER = ROOT / "server/render-server.js"
PACKAGE = ROOT / "package.json"
VUE_CONFIG = ROOT / "vue.config.js"
RENDER_YAML = ROOT / "render.yaml"
NODE_VERSION = ROOT / ".node-version"

REACTIONS_JS = base64.b64decode("LyoKICog5oi/6Ze05LqS5Yqo5Yqo55S777ya6YCB6Iqx5LiO56C46JuLCiAqIEdQTC0zLjDvvIzkvZzkuLogdG93bnNxdWFyZSDkv67mlLnniYjnmoTkuIDpg6jliIblj5HluIPjgIIKICovCmNvbnN0IEFMTE9XRURfUkVBQ1RJT05TID0gewogIGZsb3dlcjogeyBmbHlpbmc6ICLwn4y5IiwgaW1wYWN0OiBbIvCfjLgiLCAi4pyoIiwgIvCfkpYiXSB9LAogIGVnZzogeyBmbHlpbmc6ICLwn6WaIiwgaW1wYWN0OiBbIvCfkqUiLCAi8J+NsyIsICLinKgiXSB9Cn07CgpsZXQgdG9hc3RPZmZzZXQgPSAwOwoKZnVuY3Rpb24gZmluZFNlYXQocGxheWVySWQpIHsKICBpZiAoIXBsYXllcklkKSByZXR1cm4gbnVsbDsKICBjb25zdCBzZWF0cyA9IEFycmF5LmZyb20oZG9jdW1lbnQucXVlcnlTZWxlY3RvckFsbCgiW2RhdGEtcGxheWVyLWlkXSIpKTsKICBjb25zdCBzZWF0ID0gc2VhdHMuZmluZCgKICAgIGVsZW1lbnQgPT4gZWxlbWVudC5kYXRhc2V0LnBsYXllcklkID09PSBTdHJpbmcocGxheWVySWQpCiAgKTsKICByZXR1cm4gc2VhdCA/IHNlYXQucXVlcnlTZWxlY3RvcigiLnBsYXllciIpIHx8IHNlYXQgOiBudWxsOwp9CgpmdW5jdGlvbiBhZGRUb2FzdCh0ZXh0KSB7CiAgY29uc3QgdG9hc3QgPSBkb2N1bWVudC5jcmVhdGVFbGVtZW50KCJkaXYiKTsKICB0b2FzdC50ZXh0Q29udGVudCA9IHRleHQ7CiAgY29uc3Qgb2Zmc2V0ID0gdG9hc3RPZmZzZXQ7CiAgdG9hc3RPZmZzZXQgPSAodG9hc3RPZmZzZXQgKyAxKSAlIDQ7CgogIE9iamVjdC5hc3NpZ24odG9hc3Quc3R5bGUsIHsKICAgIHBvc2l0aW9uOiAiZml4ZWQiLAogICAgbGVmdDogIjUwJSIsCiAgICBib3R0b206IGAkezcgKyBvZmZzZXQgKiA2fXZoYCwKICAgIHRyYW5zZm9ybTogInRyYW5zbGF0ZVgoLTUwJSkgdHJhbnNsYXRlWSgxMnB4KSIsCiAgICB6SW5kZXg6ICIxMDAwMDIiLAogICAgcGFkZGluZzogIjlweCAxNnB4IiwKICAgIG1heFdpZHRoOiAiODh2dyIsCiAgICBib3JkZXJSYWRpdXM6ICI5OTlweCIsCiAgICBiYWNrZ3JvdW5kOiAicmdiYSgyMCwgMjAsIDIwLCAwLjkpIiwKICAgIGNvbG9yOiAiI2ZmZiIsCiAgICBmb250U2l6ZTogIjE1cHgiLAogICAgbGluZUhlaWdodDogIjEuMzUiLAogICAgdGV4dEFsaWduOiAiY2VudGVyIiwKICAgIHBvaW50ZXJFdmVudHM6ICJub25lIiwKICAgIGJveFNoYWRvdzogIjAgNnB4IDIwcHggcmdiYSgwLCAwLCAwLCAwLjQpIiwKICAgIG9wYWNpdHk6ICIwIiwKICAgIHRyYW5zaXRpb246ICJvcGFjaXR5IC4ycyBlYXNlLCB0cmFuc2Zvcm0gLjJzIGVhc2UiCiAgfSk7CgogIGRvY3VtZW50LmJvZHkuYXBwZW5kQ2hpbGQodG9hc3QpOwogIHJlcXVlc3RBbmltYXRpb25GcmFtZSgoKSA9PiB7CiAgICB0b2FzdC5zdHlsZS5vcGFjaXR5ID0gIjEiOwogICAgdG9hc3Quc3R5bGUudHJhbnNmb3JtID0gInRyYW5zbGF0ZVgoLTUwJSkgdHJhbnNsYXRlWSgwKSI7CiAgfSk7CgogIHdpbmRvdy5zZXRUaW1lb3V0KCgpID0+IHsKICAgIHRvYXN0LnN0eWxlLm9wYWNpdHkgPSAiMCI7CiAgICB0b2FzdC5zdHlsZS50cmFuc2Zvcm0gPSAidHJhbnNsYXRlWCgtNTAlKSB0cmFuc2xhdGVZKDEycHgpIjsKICAgIHdpbmRvdy5zZXRUaW1lb3V0KCgpID0+IHRvYXN0LnJlbW92ZSgpLCAyMjApOwogIH0sIDIyMDApOwp9CgpmdW5jdGlvbiBjcmVhdGVJbXBhY3QoeCwgeSwgc3ltYm9scykgewogIHN5bWJvbHMuZm9yRWFjaCgoc3ltYm9sLCBpbmRleCkgPT4gewogICAgY29uc3QgaW1wYWN0ID0gZG9jdW1lbnQuY3JlYXRlRWxlbWVudCgiZGl2Iik7CiAgICBpbXBhY3QudGV4dENvbnRlbnQgPSBzeW1ib2w7CiAgICBPYmplY3QuYXNzaWduKGltcGFjdC5zdHlsZSwgewogICAgICBwb3NpdGlvbjogImZpeGVkIiwKICAgICAgbGVmdDogYCR7eH1weGAsCiAgICAgIHRvcDogYCR7eX1weGAsCiAgICAgIHpJbmRleDogIjEwMDAwMSIsCiAgICAgIGZvbnRTaXplOiBpbmRleCA9PT0gMCA/ICI2NHB4IiA6ICIzOHB4IiwKICAgICAgbGluZUhlaWdodDogIjEiLAogICAgICBwb2ludGVyRXZlbnRzOiAibm9uZSIsCiAgICAgIHRyYW5zZm9ybTogInRyYW5zbGF0ZSgtNTAlLCAtNTAlKSBzY2FsZSguMjUpIiwKICAgICAgb3BhY2l0eTogIjEiLAogICAgICBmaWx0ZXI6ICJkcm9wLXNoYWRvdygwIDRweCA1cHggcmdiYSgwLCAwLCAwLCAuNCkpIgogICAgfSk7CiAgICBkb2N1bWVudC5ib2R5LmFwcGVuZENoaWxkKGltcGFjdCk7CgogICAgY29uc3QgYW5nbGUgPSAoaW5kZXggLSAxKSAqIDAuODsKICAgIGNvbnN0IGR4ID0gTWF0aC5jb3MoYW5nbGUpICogKDQ1ICsgaW5kZXggKiAxNCk7CiAgICBjb25zdCBkeSA9IE1hdGguc2luKGFuZ2xlKSAqICg0NSArIGluZGV4ICogMTQpIC0gMjA7CgogICAgaWYgKHR5cGVvZiBpbXBhY3QuYW5pbWF0ZSAhPT0gImZ1bmN0aW9uIikgewogICAgICB3aW5kb3cuc2V0VGltZW91dCgoKSA9PiBpbXBhY3QucmVtb3ZlKCksIDY1MCk7CiAgICAgIHJldHVybjsKICAgIH0KCiAgICBjb25zdCBhbmltYXRpb24gPSBpbXBhY3QuYW5pbWF0ZSgKICAgICAgWwogICAgICAgIHsgdHJhbnNmb3JtOiAidHJhbnNsYXRlKC01MCUsIC01MCUpIHNjYWxlKC4yNSkiLCBvcGFjaXR5OiAxIH0sCiAgICAgICAgewogICAgICAgICAgdHJhbnNmb3JtOgogICAgICAgICAgICBgdHJhbnNsYXRlKGNhbGMoLTUwJSArICR7ZHh9cHgpLCBjYWxjKC01MCUgKyAke2R5fXB4KSkgc2NhbGUoMS41KWAsCiAgICAgICAgICBvcGFjaXR5OiAwCiAgICAgICAgfQogICAgICBdLAogICAgICB7CiAgICAgICAgZHVyYXRpb246IDY1MCArIGluZGV4ICogOTAsCiAgICAgICAgZWFzaW5nOiAiY3ViaWMtYmV6aWVyKC4xNSwuOCwuMiwxKSIsCiAgICAgICAgZmlsbDogImZvcndhcmRzIgogICAgICB9CiAgICApOwogICAgYW5pbWF0aW9uLm9uZmluaXNoID0gKCkgPT4gaW1wYWN0LnJlbW92ZSgpOwogIH0pOwp9CgpmdW5jdGlvbiBydW5GbGlnaHQoc3RhcnRYLCBzdGFydFksIGVuZFgsIGVuZFksIHN5bWJvbCwgdHlwZSwgb25GaW5pc2gpIHsKICBjb25zdCBlZmZlY3QgPSBkb2N1bWVudC5jcmVhdGVFbGVtZW50KCJkaXYiKTsKICBlZmZlY3QudGV4dENvbnRlbnQgPSBzeW1ib2w7CiAgT2JqZWN0LmFzc2lnbihlZmZlY3Quc3R5bGUsIHsKICAgIHBvc2l0aW9uOiAiZml4ZWQiLAogICAgbGVmdDogIjAiLAogICAgdG9wOiAiMCIsCiAgICB6SW5kZXg6ICIxMDAwMDAiLAogICAgZm9udFNpemU6ICJjbGFtcCgzOHB4LCA3dncsIDY4cHgpIiwKICAgIGxpbmVIZWlnaHQ6ICIxIiwKICAgIHBvaW50ZXJFdmVudHM6ICJub25lIiwKICAgIGZpbHRlcjogImRyb3Atc2hhZG93KDAgNXB4IDVweCByZ2JhKDAsIDAsIDAsIC40NSkpIiwKICAgIHdpbGxDaGFuZ2U6ICJ0cmFuc2Zvcm0sIG9wYWNpdHkiCiAgfSk7CiAgZG9jdW1lbnQuYm9keS5hcHBlbmRDaGlsZChlZmZlY3QpOwoKICBjb25zdCBtaWRkbGVYID0gKHN0YXJ0WCArIGVuZFgpIC8gMjsKICBjb25zdCBkaXN0YW5jZSA9IE1hdGguaHlwb3QoZW5kWCAtIHN0YXJ0WCwgZW5kWSAtIHN0YXJ0WSk7CiAgY29uc3QgYXJjSGVpZ2h0ID0gTWF0aC5taW4oMTcwLCBNYXRoLm1heCg3MCwgZGlzdGFuY2UgKiAwLjI4KSk7CiAgY29uc3QgbWlkZGxlWSA9IE1hdGgubWluKHN0YXJ0WSwgZW5kWSkgLSBhcmNIZWlnaHQ7CiAgY29uc3QgdHVybnMgPSB0eXBlID09PSAiZWdnIiA/IDcyMCA6IDI3MDsKCiAgaWYgKHR5cGVvZiBlZmZlY3QuYW5pbWF0ZSAhPT0gImZ1bmN0aW9uIikgewogICAgZWZmZWN0LnN0eWxlLnRyYW5zZm9ybSA9CiAgICAgIGB0cmFuc2xhdGUzZCgke2VuZFh9cHgsICR7ZW5kWX1weCwgMCkgdHJhbnNsYXRlKC01MCUsIC01MCUpYDsKICAgIHdpbmRvdy5zZXRUaW1lb3V0KCgpID0+IHsKICAgICAgZWZmZWN0LnJlbW92ZSgpOwogICAgICBvbkZpbmlzaCgpOwogICAgfSwgOTAwKTsKICAgIHJldHVybjsKICB9CgogIGNvbnN0IGFuaW1hdGlvbiA9IGVmZmVjdC5hbmltYXRlKAogICAgWwogICAgICB7CiAgICAgICAgdHJhbnNmb3JtOgogICAgICAgICAgYHRyYW5zbGF0ZTNkKCR7c3RhcnRYfXB4LCAke3N0YXJ0WX1weCwgMCkgYCArCiAgICAgICAgICAidHJhbnNsYXRlKC01MCUsIC01MCUpIHNjYWxlKC41NSkgcm90YXRlKDBkZWcpIiwKICAgICAgICBvcGFjaXR5OiAwCiAgICAgIH0sCiAgICAgIHsKICAgICAgICB0cmFuc2Zvcm06CiAgICAgICAgICBgdHJhbnNsYXRlM2QoJHttaWRkbGVYfXB4LCAke21pZGRsZVl9cHgsIDApIGAgKwogICAgICAgICAgYHRyYW5zbGF0ZSgtNTAlLCAtNTAlKSBzY2FsZSgxLjI1KSByb3RhdGUoJHt0dXJucyAvIDJ9ZGVnKWAsCiAgICAgICAgb3BhY2l0eTogMSwKICAgICAgICBvZmZzZXQ6IDAuNTIKICAgICAgfSwKICAgICAgewogICAgICAgIHRyYW5zZm9ybToKICAgICAgICAgIGB0cmFuc2xhdGUzZCgke2VuZFh9cHgsICR7ZW5kWX1weCwgMCkgYCArCiAgICAgICAgICBgdHJhbnNsYXRlKC01MCUsIC01MCUpIHNjYWxlKC45NSkgcm90YXRlKCR7dHVybnN9ZGVnKWAsCiAgICAgICAgb3BhY2l0eTogMQogICAgICB9CiAgICBdLAogICAgewogICAgICBkdXJhdGlvbjogdHlwZSA9PT0gImVnZyIgPyA5MDAgOiAxMDUwLAogICAgICBlYXNpbmc6ICJjdWJpYy1iZXppZXIoLjE4LC43MiwuMjIsMSkiLAogICAgICBmaWxsOiAiZm9yd2FyZHMiCiAgICB9CiAgKTsKCiAgYW5pbWF0aW9uLm9uZmluaXNoID0gKCkgPT4gewogICAgZWZmZWN0LnJlbW92ZSgpOwogICAgb25GaW5pc2goKTsKICB9Owp9CgpleHBvcnQgZnVuY3Rpb24gcGxheVJlYWN0aW9uKGV2ZW50LCBwbGF5ZXJzKSB7CiAgY29uc3QgY29uZmlnID0gZXZlbnQgJiYgQUxMT1dFRF9SRUFDVElPTlNbZXZlbnQudHlwZV07CiAgaWYgKCFjb25maWcgfHwgIUFycmF5LmlzQXJyYXkocGxheWVycykpIHJldHVybjsKCiAgY29uc3Qgc2VuZGVyID0gcGxheWVycy5maW5kKHBsYXllciA9PiBwbGF5ZXIuaWQgPT09IGV2ZW50LmZyb21QbGF5ZXJJZCk7CiAgY29uc3QgdGFyZ2V0ID0gcGxheWVycy5maW5kKHBsYXllciA9PiBwbGF5ZXIuaWQgPT09IGV2ZW50LnRvUGxheWVySWQpOwogIGlmICghc2VuZGVyIHx8ICF0YXJnZXQpIHJldHVybjsKCiAgY29uc3Qgc2VuZGVyTmFtZSA9IHNlbmRlci5uYW1lIHx8ICLmn5DkvY3njqnlrrYiOwogIGNvbnN0IHRhcmdldE5hbWUgPSB0YXJnZXQubmFtZSB8fCAi5p+Q5L2N546p5a62IjsKICBhZGRUb2FzdCgKICAgIGV2ZW50LnR5cGUgPT09ICJmbG93ZXIiCiAgICAgID8gYCR7c2VuZGVyTmFtZX0g5ZCRICR7dGFyZ2V0TmFtZX0g6YCB5LqG5LiA5py16IqxYAogICAgICA6IGAke3NlbmRlck5hbWV9IOWQkSAke3RhcmdldE5hbWV9IOeguOS6huS4gOS4qum4oeibi2AKICApOwoKICBjb25zdCBmcm9tRWxlbWVudCA9IGZpbmRTZWF0KGV2ZW50LmZyb21QbGF5ZXJJZCk7CiAgY29uc3QgdG9FbGVtZW50ID0gZmluZFNlYXQoZXZlbnQudG9QbGF5ZXJJZCk7CiAgaWYgKCFmcm9tRWxlbWVudCB8fCAhdG9FbGVtZW50KSByZXR1cm47CgogIGNvbnN0IGZyb21SZWN0ID0gZnJvbUVsZW1lbnQuZ2V0Qm91bmRpbmdDbGllbnRSZWN0KCk7CiAgY29uc3QgdG9SZWN0ID0gdG9FbGVtZW50LmdldEJvdW5kaW5nQ2xpZW50UmVjdCgpOwogIGNvbnN0IHN0YXJ0WCA9IGZyb21SZWN0LmxlZnQgKyBmcm9tUmVjdC53aWR0aCAvIDI7CiAgY29uc3Qgc3RhcnRZID0gZnJvbVJlY3QudG9wICsgZnJvbVJlY3QuaGVpZ2h0IC8gMjsKICBjb25zdCBlbmRYID0gdG9SZWN0LmxlZnQgKyB0b1JlY3Qud2lkdGggLyAyOwogIGNvbnN0IGVuZFkgPSB0b1JlY3QudG9wICsgdG9SZWN0LmhlaWdodCAvIDI7CgogIHJ1bkZsaWdodCgKICAgIHN0YXJ0WCwKICAgIHN0YXJ0WSwKICAgIGVuZFgsCiAgICBlbmRZLAogICAgY29uZmlnLmZseWluZywKICAgIGV2ZW50LnR5cGUsCiAgICAoKSA9PiBjcmVhdGVJbXBhY3QoZW5kWCwgZW5kWSwgY29uZmlnLmltcGFjdCkKICApOwp9Cg==").decode("utf-8")
RENDER_SERVER_JS = base64.b64decode("LyoKICogUmVuZGVyIOWNleacjeWKoemDqOe9suWFpeWPo++8muWQjOaXtuaPkOS+myBkaXN0IOmdmeaAgeaWh+S7tuS4jiBXZWJTb2NrZXTjgIIKICovCmNvbnN0IGZzID0gcmVxdWlyZSgiZnMiKTsKY29uc3QgaHR0cCA9IHJlcXVpcmUoImh0dHAiKTsKY29uc3QgcGF0aCA9IHJlcXVpcmUoInBhdGgiKTsKY29uc3QgV2ViU29ja2V0ID0gcmVxdWlyZSgid3MiKTsKCmNvbnN0IFBPUlQgPSBOdW1iZXIocHJvY2Vzcy5lbnYuUE9SVCB8fCAxMDAwMCk7CmNvbnN0IERJU1RfRElSID0gcGF0aC5yZXNvbHZlKF9fZGlybmFtZSwgIi4uIiwgImRpc3QiKTsKY29uc3QgUElOR19JTlRFUlZBTCA9IDMwMDAwOwpjb25zdCBNQVhfTUVTU0FHRVNfUEVSX1dJTkRPVyA9IDE1MDsKY29uc3QgUkFURV9XSU5ET1dfTVMgPSAzMDAwMDsKY29uc3QgUkVBQ1RJT05fQ09PTERPV05fTVMgPSAyMDAwOwpjb25zdCBSRUFDVElPTl9UWVBFUyA9IG5ldyBTZXQoWyJmbG93ZXIiLCAiZWdnIl0pOwoKY29uc3QgTUlNRV9UWVBFUyA9IHsKICAiLmNzcyI6ICJ0ZXh0L2NzczsgY2hhcnNldD11dGYtOCIsCiAgIi5naWYiOiAiaW1hZ2UvZ2lmIiwKICAiLmh0bWwiOiAidGV4dC9odG1sOyBjaGFyc2V0PXV0Zi04IiwKICAiLmljbyI6ICJpbWFnZS94LWljb24iLAogICIuanBlZyI6ICJpbWFnZS9qcGVnIiwKICAiLmpwZyI6ICJpbWFnZS9qcGVnIiwKICAiLmpzIjogImFwcGxpY2F0aW9uL2phdmFzY3JpcHQ7IGNoYXJzZXQ9dXRmLTgiLAogICIuanNvbiI6ICJhcHBsaWNhdGlvbi9qc29uOyBjaGFyc2V0PXV0Zi04IiwKICAiLm1hcCI6ICJhcHBsaWNhdGlvbi9qc29uOyBjaGFyc2V0PXV0Zi04IiwKICAiLnBuZyI6ICJpbWFnZS9wbmciLAogICIuc3ZnIjogImltYWdlL3N2Zyt4bWwiLAogICIudHRmIjogImZvbnQvdHRmIiwKICAiLndvZmYiOiAiZm9udC93b2ZmIiwKICAiLndvZmYyIjogImZvbnQvd29mZjIiCn07CgpmdW5jdGlvbiBzZW5kVGV4dChyZXMsIHN0YXR1cywgYm9keSwgY29udGVudFR5cGUgPSAidGV4dC9wbGFpbjsgY2hhcnNldD11dGYtOCIpIHsKICByZXMud3JpdGVIZWFkKHN0YXR1cywgewogICAgIkNvbnRlbnQtVHlwZSI6IGNvbnRlbnRUeXBlLAogICAgIkNhY2hlLUNvbnRyb2wiOiAibm8tc3RvcmUiCiAgfSk7CiAgcmVzLmVuZChib2R5KTsKfQoKZnVuY3Rpb24gc2FmZVN0YXRpY1BhdGgodXJsUGF0aCkgewogIGxldCBkZWNvZGVkOwogIHRyeSB7CiAgICBkZWNvZGVkID0gZGVjb2RlVVJJQ29tcG9uZW50KHVybFBhdGguc3BsaXQoIj8iKVswXSk7CiAgfSBjYXRjaCAoZXJyb3IpIHsKICAgIHJldHVybiBudWxsOwogIH0KCiAgY29uc3Qgbm9ybWFsaXplZCA9IHBhdGgucG9zaXgubm9ybWFsaXplKGRlY29kZWQpOwogIGNvbnN0IHJlbGF0aXZlID0gbm9ybWFsaXplZC5yZXBsYWNlKC9eXC8rLywgIiIpOwogIGNvbnN0IHJlc29sdmVkID0gcGF0aC5yZXNvbHZlKERJU1RfRElSLCByZWxhdGl2ZSk7CiAgaWYgKHJlc29sdmVkICE9PSBESVNUX0RJUiAmJiAhcmVzb2x2ZWQuc3RhcnRzV2l0aChESVNUX0RJUiArIHBhdGguc2VwKSkgewogICAgcmV0dXJuIG51bGw7CiAgfQogIHJldHVybiByZXNvbHZlZDsKfQoKZnVuY3Rpb24gc2VydmVGaWxlKHJlcywgZmlsZVBhdGgpIHsKICBmcy5zdGF0KGZpbGVQYXRoLCAoc3RhdEVycm9yLCBzdGF0cykgPT4gewogICAgaWYgKHN0YXRFcnJvciB8fCAhc3RhdHMuaXNGaWxlKCkpIHsKICAgICAgY29uc3QgaW5kZXhQYXRoID0gcGF0aC5qb2luKERJU1RfRElSLCAiaW5kZXguaHRtbCIpOwogICAgICBmcy5yZWFkRmlsZShpbmRleFBhdGgsIChpbmRleEVycm9yLCBpbmRleERhdGEpID0+IHsKICAgICAgICBpZiAoaW5kZXhFcnJvcikgewogICAgICAgICAgc2VuZFRleHQocmVzLCA1MDMsICLliY3nq6/lsJrmnKrmnoTlu7rjgILor7flhYjmiafooYwgbnBtIHJ1biBidWlsZOOAgiIpOwogICAgICAgICAgcmV0dXJuOwogICAgICAgIH0KICAgICAgICByZXMud3JpdGVIZWFkKDIwMCwgewogICAgICAgICAgIkNvbnRlbnQtVHlwZSI6IE1JTUVfVFlQRVNbIi5odG1sIl0sCiAgICAgICAgICAiQ2FjaGUtQ29udHJvbCI6ICJuby1jYWNoZSIKICAgICAgICB9KTsKICAgICAgICByZXMuZW5kKGluZGV4RGF0YSk7CiAgICAgIH0pOwogICAgICByZXR1cm47CiAgICB9CgogICAgY29uc3QgZXh0ZW5zaW9uID0gcGF0aC5leHRuYW1lKGZpbGVQYXRoKS50b0xvd2VyQ2FzZSgpOwogICAgcmVzLndyaXRlSGVhZCgyMDAsIHsKICAgICAgIkNvbnRlbnQtVHlwZSI6IE1JTUVfVFlQRVNbZXh0ZW5zaW9uXSB8fCAiYXBwbGljYXRpb24vb2N0ZXQtc3RyZWFtIiwKICAgICAgIkNhY2hlLUNvbnRyb2wiOgogICAgICAgIGV4dGVuc2lvbiA9PT0gIi5odG1sIgogICAgICAgICAgPyAibm8tY2FjaGUiCiAgICAgICAgICA6ICJwdWJsaWMsIG1heC1hZ2U9ODY0MDAsIGltbXV0YWJsZSIKICAgIH0pOwoKICAgIGNvbnN0IHN0cmVhbSA9IGZzLmNyZWF0ZVJlYWRTdHJlYW0oZmlsZVBhdGgpOwogICAgc3RyZWFtLm9uKCJlcnJvciIsICgpID0+IHsKICAgICAgaWYgKCFyZXMuaGVhZGVyc1NlbnQpIHNlbmRUZXh0KHJlcywgNTAwLCAi6K+75Y+W5paH5Lu25aSx6LSlIik7CiAgICAgIGVsc2UgcmVzLmRlc3Ryb3koKTsKICAgIH0pOwogICAgc3RyZWFtLnBpcGUocmVzKTsKICB9KTsKfQoKY29uc3Qgc2VydmVyID0gaHR0cC5jcmVhdGVTZXJ2ZXIoKHJlcSwgcmVzKSA9PiB7CiAgaWYgKHJlcS51cmwgPT09ICIvaGVhbHRoeiIpIHsKICAgIHNlbmRUZXh0KHJlcywgMjAwLCAib2siKTsKICAgIHJldHVybjsKICB9CiAgaWYgKHJlcS51cmwgJiYgcmVxLnVybC5zdGFydHNXaXRoKCIvd3MvIikpIHsKICAgIHNlbmRUZXh0KHJlcywgNDI2LCAi6K+35L2/55SoIFdlYlNvY2tldCDov57mjqUiKTsKICAgIHJldHVybjsKICB9CgogIGNvbnN0IGZpbGVQYXRoID0gc2FmZVN0YXRpY1BhdGgocmVxLnVybCB8fCAiLyIpOwogIGlmICghZmlsZVBhdGgpIHsKICAgIHNlbmRUZXh0KHJlcywgNDAwLCAi5peg5pWI6Lev5b6EIik7CiAgICByZXR1cm47CiAgfQoKICBzZXJ2ZUZpbGUoCiAgICByZXMsCiAgICByZXEudXJsID09PSAiLyIgfHwgcmVxLnVybCA9PT0gIiIKICAgICAgPyBwYXRoLmpvaW4oRElTVF9ESVIsICJpbmRleC5odG1sIikKICAgICAgOiBmaWxlUGF0aAogICk7Cn0pOwoKY29uc3Qgd3NzID0gbmV3IFdlYlNvY2tldC5TZXJ2ZXIoeyBub1NlcnZlcjogdHJ1ZSB9KTsKY29uc3QgY2hhbm5lbHMgPSBuZXcgTWFwKCk7CgpmdW5jdGlvbiBzYW5pdGl6ZUNvbm5lY3Rpb25QYXRoKHJlcSkgewogIGNvbnN0IHJlcXVlc3RVcmwgPSBuZXcgVVJMKHJlcS51cmwsICJodHRwOi8vbG9jYWxob3N0Iik7CiAgY29uc3QgcGFydHMgPSByZXF1ZXN0VXJsLnBhdGhuYW1lLnNwbGl0KCIvIikuZmlsdGVyKEJvb2xlYW4pOwogIGlmIChwYXJ0cy5sZW5ndGggIT09IDMgfHwgcGFydHNbMF0gIT09ICJ3cyIpIHJldHVybiBudWxsOwoKICBjb25zdCBjaGFubmVsID0gcGFydHNbMV0udG9Mb3dlckNhc2UoKTsKICBjb25zdCBwbGF5ZXJJZCA9IHBhcnRzWzJdLnRvTG93ZXJDYXNlKCk7CiAgaWYgKCEvXlthLXowLTldezEsMTB9JC8udGVzdChjaGFubmVsKSkgcmV0dXJuIG51bGw7CiAgaWYgKHBsYXllcklkICE9PSAiaG9zdCIgJiYgIS9eW2EtejAtOV17MSw2NH0kLy50ZXN0KHBsYXllcklkKSkgcmV0dXJuIG51bGw7CiAgcmV0dXJuIHsgY2hhbm5lbCwgcGxheWVySWQgfTsKfQoKZnVuY3Rpb24gb3JpZ2luQWxsb3dlZChyZXEpIHsKICBjb25zdCBvcmlnaW4gPSByZXEuaGVhZGVycy5vcmlnaW47CiAgaWYgKCFvcmlnaW4pIHJldHVybiB0cnVlOwogIHRyeSB7CiAgICBjb25zdCBvcmlnaW5VcmwgPSBuZXcgVVJMKG9yaWdpbik7CiAgICBjb25zdCBmb3J3YXJkZWRIb3N0ID0KICAgICAgcmVxLmhlYWRlcnNbIngtZm9yd2FyZGVkLWhvc3QiXSB8fCByZXEuaGVhZGVycy5ob3N0IHx8ICIiOwogICAgaWYgKAogICAgICBvcmlnaW5VcmwuaG9zdG5hbWUgPT09ICJsb2NhbGhvc3QiIHx8CiAgICAgIG9yaWdpblVybC5ob3N0bmFtZSA9PT0gIjEyNy4wLjAuMSIKICAgICkgewogICAgICByZXR1cm4gdHJ1ZTsKICAgIH0KICAgIHJldHVybiBvcmlnaW5VcmwuaG9zdCA9PT0gZm9yd2FyZGVkSG9zdDsKICB9IGNhdGNoIChlcnJvcikgewogICAgcmV0dXJuIGZhbHNlOwogIH0KfQoKc2VydmVyLm9uKCJ1cGdyYWRlIiwgKHJlcSwgc29ja2V0LCBoZWFkKSA9PiB7CiAgY29uc3QgY29ubmVjdGlvbiA9IHNhbml0aXplQ29ubmVjdGlvblBhdGgocmVxKTsKICBpZiAoIWNvbm5lY3Rpb24gfHwgIW9yaWdpbkFsbG93ZWQocmVxKSkgewogICAgc29ja2V0LndyaXRlKCJIVFRQLzEuMSA0MDMgRm9yYmlkZGVuXHJcblxyXG4iKTsKICAgIHNvY2tldC5kZXN0cm95KCk7CiAgICByZXR1cm47CiAgfQoKICB3c3MuaGFuZGxlVXBncmFkZShyZXEsIHNvY2tldCwgaGVhZCwgd3MgPT4gewogICAgd3MuY2hhbm5lbCA9IGNvbm5lY3Rpb24uY2hhbm5lbDsKICAgIHdzLnBsYXllcklkID0gY29ubmVjdGlvbi5wbGF5ZXJJZDsKICAgIHdzcy5lbWl0KCJjb25uZWN0aW9uIiwgd3MsIHJlcSk7CiAgfSk7Cn0pOwoKZnVuY3Rpb24gZ2V0Q2hhbm5lbChjaGFubmVsKSB7CiAgaWYgKCFjaGFubmVscy5oYXMoY2hhbm5lbCkpIGNoYW5uZWxzLnNldChjaGFubmVsLCBuZXcgU2V0KCkpOwogIHJldHVybiBjaGFubmVscy5nZXQoY2hhbm5lbCk7Cn0KCmZ1bmN0aW9uIGJyb2FkY2FzdChjaGFubmVsLCBwYXlsb2FkLCBleGNsdWRlID0gbnVsbCkgewogIGNvbnN0IGNsaWVudHMgPSBjaGFubmVscy5nZXQoY2hhbm5lbCk7CiAgaWYgKCFjbGllbnRzKSByZXR1cm47CiAgY29uc3QgZGF0YSA9CiAgICB0eXBlb2YgcGF5bG9hZCA9PT0gInN0cmluZyIgfHwgQnVmZmVyLmlzQnVmZmVyKHBheWxvYWQpCiAgICAgID8gcGF5bG9hZAogICAgICA6IEpTT04uc3RyaW5naWZ5KHBheWxvYWQpOwoKICBjbGllbnRzLmZvckVhY2goY2xpZW50ID0+IHsKICAgIGlmICgKICAgICAgY2xpZW50ICE9PSBleGNsdWRlICYmCiAgICAgIGNsaWVudC5yZWFkeVN0YXRlID09PSBXZWJTb2NrZXQuT1BFTgogICAgKSB7CiAgICAgIGNsaWVudC5zZW5kKGRhdGEpOwogICAgfQogIH0pOwp9CgpmdW5jdGlvbiBzZW5kRGlyZWN0KGNoYW5uZWwsIHNlbmRlciwgcm91dGluZ1RhYmxlKSB7CiAgaWYgKCFyb3V0aW5nVGFibGUgfHwgdHlwZW9mIHJvdXRpbmdUYWJsZSAhPT0gIm9iamVjdCIpIHJldHVybjsKICBjb25zdCBjbGllbnRzID0gY2hhbm5lbHMuZ2V0KGNoYW5uZWwpOwogIGlmICghY2xpZW50cykgcmV0dXJuOwoKICBjbGllbnRzLmZvckVhY2goY2xpZW50ID0+IHsKICAgIGNvbnN0IG1lc3NhZ2UgPSByb3V0aW5nVGFibGVbY2xpZW50LnBsYXllcklkXTsKICAgIGlmICgKICAgICAgY2xpZW50ICE9PSBzZW5kZXIgJiYKICAgICAgbWVzc2FnZSAmJgogICAgICBjbGllbnQucmVhZHlTdGF0ZSA9PT0gV2ViU29ja2V0Lk9QRU4KICAgICkgewogICAgICBjbGllbnQuc2VuZChKU09OLnN0cmluZ2lmeShtZXNzYWdlKSk7CiAgICB9CiAgfSk7Cn0KCmZ1bmN0aW9uIHJhdGVMaW1pdFBhc3NlZCh3cykgewogIGNvbnN0IG5vdyA9IERhdGUubm93KCk7CiAgaWYgKCF3cy5yYXRlV2luZG93U3RhcnRlZEF0IHx8IG5vdyAtIHdzLnJhdGVXaW5kb3dTdGFydGVkQXQgPj0gUkFURV9XSU5ET1dfTVMpIHsKICAgIHdzLnJhdGVXaW5kb3dTdGFydGVkQXQgPSBub3c7CiAgICB3cy5tZXNzYWdlQ291bnQgPSAwOwogIH0KICB3cy5tZXNzYWdlQ291bnQgKz0gMTsKICByZXR1cm4gd3MubWVzc2FnZUNvdW50IDw9IE1BWF9NRVNTQUdFU19QRVJfV0lORE9XOwp9CgpmdW5jdGlvbiBoYW5kbGVSZWFjdGlvbih3cywgcGF5bG9hZCkgewogIGlmICh3cy5wbGF5ZXJJZCA9PT0gImhvc3QiKSByZXR1cm47CiAgaWYgKCFwYXlsb2FkIHx8ICFSRUFDVElPTl9UWVBFUy5oYXMocGF5bG9hZC50eXBlKSkgcmV0dXJuOwoKICBjb25zdCBub3cgPSBEYXRlLm5vdygpOwogIGlmIChub3cgLSB3cy5sYXN0UmVhY3Rpb25BdCA8IFJFQUNUSU9OX0NPT0xET1dOX01TKSByZXR1cm47CgogIGNvbnN0IHRvUGxheWVySWQgPQogICAgdHlwZW9mIHBheWxvYWQudG9QbGF5ZXJJZCA9PT0gInN0cmluZyIKICAgICAgPyBwYXlsb2FkLnRvUGxheWVySWQudG9Mb3dlckNhc2UoKQogICAgICA6ICIiOwoKICBpZiAoCiAgICAhL15bYS16MC05XXsxLDY0fSQvLnRlc3QodG9QbGF5ZXJJZCkgfHwKICAgIHRvUGxheWVySWQgPT09IHdzLnBsYXllcklkCiAgKSB7CiAgICByZXR1cm47CiAgfQoKICBjb25zdCBjbGllbnRzID0gY2hhbm5lbHMuZ2V0KHdzLmNoYW5uZWwpOwogIGNvbnN0IHRhcmdldElzT25saW5lID0KICAgIGNsaWVudHMgJiYKICAgIEFycmF5LmZyb20oY2xpZW50cykuc29tZSgKICAgICAgY2xpZW50ID0+CiAgICAgICAgY2xpZW50LnJlYWR5U3RhdGUgPT09IFdlYlNvY2tldC5PUEVOICYmCiAgICAgICAgY2xpZW50LnBsYXllcklkID09PSB0b1BsYXllcklkCiAgICApOwoKICBpZiAoIXRhcmdldElzT25saW5lKSByZXR1cm47CiAgd3MubGFzdFJlYWN0aW9uQXQgPSBub3c7CgogIGJyb2FkY2FzdCh3cy5jaGFubmVsLCBbCiAgICAicmVhY3Rpb24iLAogICAgewogICAgICBpZDogYCR7bm93fS0ke01hdGgucmFuZG9tKCkudG9TdHJpbmcoMzYpLnNsaWNlKDIsIDEwKX1gLAogICAgICBmcm9tUGxheWVySWQ6IHdzLnBsYXllcklkLAogICAgICB0b1BsYXllcklkLAogICAgICB0eXBlOiBwYXlsb2FkLnR5cGUsCiAgICAgIGNyZWF0ZWRBdDogbm93CiAgICB9CiAgXSk7Cn0KCndzcy5vbigiY29ubmVjdGlvbiIsIHdzID0+IHsKICBjb25zdCBjaGFubmVsQ2xpZW50cyA9IGdldENoYW5uZWwod3MuY2hhbm5lbCk7CgogIGlmICgKICAgIHdzLnBsYXllcklkID09PSAiaG9zdCIgJiYKICAgIEFycmF5LmZyb20oY2hhbm5lbENsaWVudHMpLnNvbWUoCiAgICAgIGNsaWVudCA9PgogICAgICAgIGNsaWVudC5wbGF5ZXJJZCA9PT0gImhvc3QiICYmCiAgICAgICAgY2xpZW50LnJlYWR5U3RhdGUgPT09IFdlYlNvY2tldC5PUEVOCiAgICApCiAgKSB7CiAgICB3cy5jbG9zZSgxMDAwLCBg5oi/6Ze04oCcJHt3cy5jaGFubmVsfeKAneW3sue7j+WtmOWcqOivtOS5puS6umApOwogICAgcmV0dXJuOwogIH0KCiAgd3MuaXNBbGl2ZSA9IHRydWU7CiAgd3MucGluZ1N0YXJ0ZWRBdCA9IERhdGUubm93KCk7CiAgd3MubGF0ZW5jeSA9IDA7CiAgd3MucmF0ZVdpbmRvd1N0YXJ0ZWRBdCA9IERhdGUubm93KCk7CiAgd3MubWVzc2FnZUNvdW50ID0gMDsKICB3cy5sYXN0UmVhY3Rpb25BdCA9IDA7CiAgY2hhbm5lbENsaWVudHMuYWRkKHdzKTsKCiAgd3Mub24oInBvbmciLCAoKSA9PiB7CiAgICB3cy5pc0FsaXZlID0gdHJ1ZTsKICAgIHdzLmxhdGVuY3kgPSBNYXRoLnJvdW5kKChEYXRlLm5vdygpIC0gd3MucGluZ1N0YXJ0ZWRBdCkgLyAyKTsKICB9KTsKCiAgd3Mub24oIm1lc3NhZ2UiLCByYXdEYXRhID0+IHsKICAgIGlmICghcmF0ZUxpbWl0UGFzc2VkKHdzKSkgewogICAgICB3cy5jbG9zZSgxMDA4LCAi5raI5oGv5Y+R6YCB6L+H5LqO6aKR57mB77yM6K+35Yi35paw6aG16Z2i5ZCO6YeN6K+VIik7CiAgICAgIHJldHVybjsKICAgIH0KCiAgICBsZXQgY29tbWFuZDsKICAgIGxldCBwYXlsb2FkOwogICAgdHJ5IHsKICAgICAgW2NvbW1hbmQsIHBheWxvYWRdID0gSlNPTi5wYXJzZShyYXdEYXRhLnRvU3RyaW5nKCkpOwogICAgfSBjYXRjaCAoZXJyb3IpIHsKICAgICAgcmV0dXJuOwogICAgfQoKICAgIHN3aXRjaCAoY29tbWFuZCkgewogICAgICBjYXNlICJwaW5nIjoKICAgICAgICBjaGFubmVsQ2xpZW50cy5mb3JFYWNoKGNsaWVudCA9PiB7CiAgICAgICAgICBpZiAoCiAgICAgICAgICAgIGNsaWVudCAhPT0gd3MgJiYKICAgICAgICAgICAgY2xpZW50LnJlYWR5U3RhdGUgPT09IFdlYlNvY2tldC5PUEVOICYmCiAgICAgICAgICAgICh3cy5wbGF5ZXJJZCA9PT0gImhvc3QiIHx8IGNsaWVudC5wbGF5ZXJJZCA9PT0gImhvc3QiKQogICAgICAgICAgKSB7CiAgICAgICAgICAgIGNvbnN0IG1lc3NhZ2UgPSBKU09OLnN0cmluZ2lmeShbInBpbmciLCBwYXlsb2FkXSkucmVwbGFjZSgKICAgICAgICAgICAgICAvbGF0ZW5jeS8sCiAgICAgICAgICAgICAgU3RyaW5nKChjbGllbnQubGF0ZW5jeSB8fCAwKSArICh3cy5sYXRlbmN5IHx8IDApKQogICAgICAgICAgICApOwogICAgICAgICAgICBjbGllbnQuc2VuZChtZXNzYWdlKTsKICAgICAgICAgIH0KICAgICAgICB9KTsKICAgICAgICBicmVhazsKICAgICAgY2FzZSAiZGlyZWN0IjoKICAgICAgICBzZW5kRGlyZWN0KHdzLmNoYW5uZWwsIHdzLCBwYXlsb2FkKTsKICAgICAgICBicmVhazsKICAgICAgY2FzZSAicmVhY3Rpb24iOgogICAgICAgIGhhbmRsZVJlYWN0aW9uKHdzLCBwYXlsb2FkKTsKICAgICAgICBicmVhazsKICAgICAgZGVmYXVsdDoKICAgICAgICBicm9hZGNhc3Qod3MuY2hhbm5lbCwgcmF3RGF0YSwgd3MpOwogICAgICAgIGJyZWFrOwogICAgfQogIH0pOwoKICB3cy5vbigiY2xvc2UiLCAoKSA9PiB7CiAgICBjb25zdCBjbGllbnRzID0gY2hhbm5lbHMuZ2V0KHdzLmNoYW5uZWwpOwogICAgaWYgKCFjbGllbnRzKSByZXR1cm47CiAgICBjbGllbnRzLmRlbGV0ZSh3cyk7CiAgICBpZiAoY2xpZW50cy5zaXplID09PSAwKSBjaGFubmVscy5kZWxldGUod3MuY2hhbm5lbCk7CiAgfSk7CgogIHdzLm9uKCJlcnJvciIsIGVycm9yID0+IHsKICAgIGNvbnNvbGUuZXJyb3IoYFt3c10gJHt3cy5jaGFubmVsfS8ke3dzLnBsYXllcklkfTpgLCBlcnJvci5tZXNzYWdlKTsKICB9KTsKfSk7Cgpjb25zdCBoZWFydGJlYXRUaW1lciA9IHNldEludGVydmFsKCgpID0+IHsKICB3c3MuY2xpZW50cy5mb3JFYWNoKHdzID0+IHsKICAgIGlmICh3cy5pc0FsaXZlID09PSBmYWxzZSkgewogICAgICB3cy50ZXJtaW5hdGUoKTsKICAgICAgcmV0dXJuOwogICAgfQogICAgd3MuaXNBbGl2ZSA9IGZhbHNlOwogICAgd3MucGluZ1N0YXJ0ZWRBdCA9IERhdGUubm93KCk7CiAgICB3cy5waW5nKCk7CiAgfSk7Cn0sIFBJTkdfSU5URVJWQUwpOwoKc2VydmVyLm9uKCJjbG9zZSIsICgpID0+IGNsZWFySW50ZXJ2YWwoaGVhcnRiZWF0VGltZXIpKTsKc2VydmVyLmxpc3RlbihQT1JULCAiMC4wLjAuMCIsICgpID0+IHsKICBjb25zb2xlLmxvZyhgQ2xvY2t0b3dlciBzZXJ2ZXIgbGlzdGVuaW5nIG9uIHBvcnQgJHtQT1JUfWApOwogIGNvbnNvbGUubG9nKGBTdGF0aWMgZGlyZWN0b3J5OiAke0RJU1RfRElSfWApOwp9KTsK").decode("utf-8")
RENDER_YAML_TEXT = base64.b64decode("c2VydmljZXM6CiAgLSB0eXBlOiB3ZWIKICAgIG5hbWU6IGNsb2NrdG93ZXItcmVhY3Rpb25zCiAgICBydW50aW1lOiBub2RlCiAgICBwbGFuOiBmcmVlCiAgICBidWlsZENvbW1hbmQ6IG5wbSBjaSAmJiBucG0gcnVuIGJ1aWxkCiAgICBzdGFydENvbW1hbmQ6IG5wbSBzdGFydAogICAgaGVhbHRoQ2hlY2tQYXRoOiAvaGVhbHRoegogICAgYXV0b0RlcGxveVRyaWdnZXI6IGNvbW1pdAogICAgZW52VmFyczoKICAgICAgLSBrZXk6IE5PREVfVkVSU0lPTgogICAgICAgIHZhbHVlOiAyMi4yMi4wCg==").decode("utf-8")

class PatchError(RuntimeError):
    pass

def read_text(path):
    return path.read_text(encoding="utf-8")

def write_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")

def replace_once(content, old, new, label):
    count = content.count(old)
    if count != 1:
        raise PatchError(
            f"{label}：预期找到 1 处，实际找到 {count} 处。请确认使用 develop 分支。"
        )
    return content.replace(old, new, 1)

def backup_files(paths):
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_root = ROOT / ".reaction-backup" / stamp
    for path in paths:
        if not path.exists():
            continue
        relative = path.relative_to(ROOT)
        destination = backup_root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
    return backup_root

def patch_player():
    content = read_text(PLAYER)
    if "REACTION_FEATURE_V1" in content:
        print("跳过 Player.vue：互动功能已经安装。")
        return

    content = replace_once(
        content,
        '<li :style="zoom">',
        '<li\n    :style="zoom"\n    :data-player-id="player.id || null"\n  >',
        "Player.vue 玩家座位定位属性",
    )

    match = re.search(
        r'(?P<indent>^[ \t]*)<li\s*\n(?P=indent)[ \t]+@click="claimSeat"',
        content,
        flags=re.MULTILINE,
    )
    if not match:
        raise PatchError("Player.vue：找不到 claimSeat 菜单位置。")

    indent = match.group("indent")
    lines = [
        "<!-- REACTION_FEATURE_V1 -->",
        '<template v-if="canReactToPlayer">',
        '  <li @click.stop="sendReaction(\'flower\')">',
        '    <span aria-hidden="true">🌹</span>',
        "    送花",
        "  </li>",
        '  <li @click.stop="sendReaction(\'egg\')">',
        '    <span aria-hidden="true">🥚</span>',
        "    砸蛋",
        "  </li>",
        "</template>",
        "",
    ]
    menu = "\n".join(indent + line if line else "" for line in lines) + "\n"
    content = content[:match.start()] + menu + content[match.start():]

    anchor = '    ...mapGetters({ nightOrder: "players/nightOrder" }),\n'
    computed = """    canReactToPlayer() {
      return (
        this.session.isSpectator &&
        Boolean(this.session.sessionId) &&
        Boolean(this.player.id) &&
        this.player.id !== this.session.playerId &&
        this.players.some(player => player.id === this.session.playerId)
      );
    },
"""
    content = replace_once(content, anchor, anchor + computed, "Player.vue 显示条件")

    methods_anchor = "  methods: {\n"
    methods = """    sendReaction(type) {
      if (!this.canReactToPlayer) return;

      this.$store.commit("session/sendReaction", {
        toPlayerId: this.player.id,
        type
      });

      this.isMenuOpen = false;
    },
"""
    content = replace_once(
        content, methods_anchor, methods_anchor + methods, "Player.vue 点击方法"
    )
    write_text(PLAYER, content)
    print("已修改 src/components/Player.vue")

def patch_session():
    content = read_text(SESSION)
    if "sendReaction() {}" in content:
        print("跳过 session.js：互动 mutation 已存在。")
        return
    anchor = '  distributeRoles: set("isRolesDistributed"),\n'
    content = replace_once(
        content, anchor, anchor + "  sendReaction() {},\n", "session.js mutation"
    )
    write_text(SESSION, content)
    print("已修改 src/store/modules/session.js")

def patch_socket():
    content = read_text(SOCKET)
    if "REACTION_SOCKET_V1" in content:
        print("跳过 socket.js：互动通信已经安装。")
        return

    content = replace_once(
        content,
        "class LiveSession {",
        'import { playReaction } from "../reactions";\n\nclass LiveSession {',
        "socket.js 导入",
    )
    content, count = re.subn(
        r'this\._wss\s*=\s*"wss://live\.clocktower\.online:8080/";',
        """this._wss =
      (window.location.protocol === "https:" ? "wss://" : "ws://") +
      window.location.host +
      "/ws/";""",
        content,
        count=1,
    )
    if count != 1:
        raise PatchError("socket.js：找不到原 WebSocket 地址。")

    pings = "    this._pings = {}; // map of player IDs to ping\n"
    content = replace_once(
        content,
        pings,
        pings + "    this._lastReactionAt = 0; // REACTION_SOCKET_V1\n",
        "socket.js 冷却",
    )

    pronouns = '      case "pronouns":\n'
    reaction_case = """      case "reaction":
        this._showReaction(params);
        break;
"""
    content = replace_once(
        content, pronouns, reaction_case + pronouns, "socket.js 接收消息"
    )

    class_end = """  removePlayer(payload) {
    if (this._isSpectator) return;
    this._send("remove", payload);
  }
}
"""
    methods = """  removePlayer(payload) {
    if (this._isSpectator) return;
    this._send("remove", payload);
  }

  sendReaction({ toPlayerId, type } = {}) {
    const now = Date.now();
    const fromPlayerId = this._store.state.session.playerId;
    const players = this._store.state.players.players;

    if (!this._isSpectator) return;
    if (!["flower", "egg"].includes(type)) return;
    if (!fromPlayerId || !toPlayerId || fromPlayerId === toPlayerId) return;
    if (now - this._lastReactionAt < 2000) return;

    const senderIsSeated = players.some(player => player.id === fromPlayerId);
    const targetIsSeated = players.some(player => player.id === toPlayerId);
    if (!senderIsSeated || !targetIsSeated) return;

    this._lastReactionAt = now;
    this._send("reaction", { toPlayerId, type });
  }

  _showReaction(event) {
    playReaction(event, this._store.state.players.players);
  }
}
"""
    content = replace_once(content, class_end, methods, "socket.js 互动方法")

    claim = """      case "session/claimSeat":
        session.claimSeat(payload);
        break;
"""
    subscription = """      case "session/sendReaction":
        session.sendReaction(payload);
        break;
"""
    content = replace_once(
        content, claim, claim + subscription, "socket.js Vuex 订阅"
    )
    write_text(SOCKET, content)
    print("已修改 src/store/socket.js")

def patch_package():
    package = json.loads(read_text(PACKAGE))
    package.setdefault("scripts", {})["start"] = "node server/render-server.js"
    package["engines"] = {"node": ">=22.0.0 <23"}
    write_text(PACKAGE, json.dumps(package, ensure_ascii=False, indent=2) + "\n")
    print("已修改 package.json")

def main():
    required = [PLAYER, SESSION, SOCKET, PACKAGE, VUE_CONFIG]
    missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
    if missing:
        print("安装失败：当前目录不是 townsquare 仓库根目录。", file=sys.stderr)
        print("缺少：" + ", ".join(missing), file=sys.stderr)
        return 1

    backup = backup_files(required + [REACTIONS, SERVER, RENDER_YAML, NODE_VERSION])
    print("原文件已备份到：" + str(backup.relative_to(ROOT)))
    try:
        patch_player()
        patch_session()
        patch_socket()
        patch_package()
        write_text(REACTIONS, REACTIONS_JS)
        write_text(SERVER, RENDER_SERVER_JS)
        write_text(RENDER_YAML, RENDER_YAML_TEXT)
        write_text(NODE_VERSION, "22.22.0\n")
    except Exception as error:
        print("\n安装失败：" + str(error), file=sys.stderr)
        print("备份位置：" + str(backup), file=sys.stderr)
        return 1

    print("\n安装完成。接下来运行：")
    print("npm ci")
    print("npm run build")
    print("npm start")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
