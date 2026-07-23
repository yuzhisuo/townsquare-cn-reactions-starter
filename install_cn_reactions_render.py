#!/usr/bin/env python3
"""
Townsquare 简体中文 + 送花/砸蛋 + Render 一键安装器。

适配 bra1n/townsquare develop 分支（项目版本 2.16.x）。
角色翻译来源：ThePandemoniumInstitute/botc-translations。
"""

from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import re
import shutil
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path.cwd()
HERE = Path(__file__).resolve().parent
CORE_INSTALLER = HERE / "install_render_reactions_core.py"
CACHE_DIR = ROOT / ".botc-translation-cache"
EN_URL = "https://raw.githubusercontent.com/ThePandemoniumInstitute/botc-translations/main/game/en.json"
ZH_URL = "https://raw.githubusercontent.com/ThePandemoniumInstitute/botc-translations/main/game/zh_Hans.json"

REQUIRED = [
    ROOT / "package.json",
    ROOT / "src/roles.json",
    ROOT / "src/fabled.json",
    ROOT / "src/editions.json",
    ROOT / "src/components/Player.vue",
    ROOT / "src/store/socket.js",
]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def save_json(path: Path, data: Any) -> None:
    write(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def backup(paths: list[Path]) -> Path:
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    destination = ROOT / ".cn-reactions-backup" / stamp
    for path in paths:
        if not path.exists():
            continue
        target = destination / path.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    return destination


def download_json(url: str, target: Path) -> dict[str, Any]:
    target.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "townsquare-cn-installer/1.0",
            "Accept": "application/json,text/plain,*/*",
        },
    )
    # Codespaces 和 Render 使用正常 CA；此处保留系统默认证书验证。
    context = ssl.create_default_context()
    with urllib.request.urlopen(request, timeout=45, context=context) as response:
        raw = response.read()
    target.write_bytes(raw)
    return json.loads(raw.decode("utf-8"))


def obtain_translations(offline_dir: Path | None, refresh: bool) -> tuple[dict, dict]:
    if offline_dir:
        en_path = offline_dir / "en.json"
        zh_path = offline_dir / "zh_Hans.json"
        if not en_path.exists() or not zh_path.exists():
            raise RuntimeError(
                "离线目录中必须同时包含 en.json 和 zh_Hans.json。"
            )
        return load_json(en_path), load_json(zh_path)

    en_cache = CACHE_DIR / "en.json"
    zh_cache = CACHE_DIR / "zh_Hans.json"
    if not refresh and en_cache.exists() and zh_cache.exists():
        print("使用本地翻译缓存：.botc-translation-cache/")
        return load_json(en_cache), load_json(zh_cache)

    try:
        print("正在下载官方英文索引……")
        en = download_json(EN_URL, en_cache)
        print("正在下载官方简体中文翻译……")
        zh = download_json(ZH_URL, zh_cache)
        return en, zh
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        if en_cache.exists() and zh_cache.exists():
            print("在线下载失败，改用已有缓存。")
            return load_json(en_cache), load_json(zh_cache)
        raise RuntimeError(
            "无法下载翻译文件。请确认 Codespace 可以访问 GitHub，然后重试；"
            "也可以下载 en.json 与 zh_Hans.json 后使用 --offline-dir。\n"
            f"错误：{exc}"
        ) from exc


def normalized(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", text.casefold())


def clean_night_instruction(text: str) -> str:
    if not text:
        return ""
    text = text.replace(":reminder:", "【放置提示标记】")
    text = re.sub(r"\*(\d+)\*", r"\1号", text)
    return text.strip()


def build_reminder_lookup(en: dict, zh: dict) -> dict[str, str]:
    result: dict[str, str] = {}
    en_reminders = en.get("reminders", {})
    zh_reminders = zh.get("reminders", {})
    for key, english in en_reminders.items():
        chinese = zh_reminders.get(key)
        if isinstance(english, str) and isinstance(chinese, str):
            result.setdefault(normalized(english), chinese)
            result.setdefault(normalized(key), chinese)
    return result


def translate_reminder_list(values: list, lookup: dict[str, str]) -> list:
    translated = []
    for value in values or []:
        if isinstance(value, str):
            translated.append(lookup.get(normalized(value), value))
        else:
            translated.append(value)
    return translated


def translate_roles_file(path: Path, zh: dict, reminder_lookup: dict[str, str]) -> tuple[int, int]:
    data = load_json(path)
    zh_roles = zh.get("roles", {})
    translated = 0
    missing = 0
    for role in data:
        role_id = role.get("id")
        entry = zh_roles.get(role_id, {})
        if not entry:
            missing += 1
            continue
        if entry.get("name"):
            role["name"] = entry["name"]
        if entry.get("ability"):
            role["ability"] = entry["ability"]
        if entry.get("first") is not None:
            role["firstNightReminder"] = clean_night_instruction(entry.get("first", ""))
        if entry.get("other") is not None:
            role["otherNightReminder"] = clean_night_instruction(entry.get("other", ""))
        if "reminders" in role:
            role["reminders"] = translate_reminder_list(role.get("reminders", []), reminder_lookup)
        if "remindersGlobal" in role:
            role["remindersGlobal"] = translate_reminder_list(
                role.get("remindersGlobal", []), reminder_lookup
            )
        translated += 1
    save_json(path, data)
    return translated, missing


def translate_editions(zh: dict) -> None:
    path = ROOT / "src/editions.json"
    data = load_json(path)
    zh_editions = zh.get("editions", {})
    levels = {"Beginner": "入门", "Intermediate": "进阶", "Advanced": "高阶"}
    for edition in data:
        entry = zh_editions.get(edition.get("id"), {})
        if entry.get("name"):
            edition["name"] = entry["name"]
        if entry.get("description"):
            edition["description"] = entry["description"]
        if edition.get("level") in levels:
            edition["level"] = levels[edition["level"]]
        if edition.get("author") == "The Pandemonium Institute":
            edition["author"] = "The Pandemonium Institute"
    save_json(path, data)


def translate_hatred(zh: dict) -> int:
    path = ROOT / "src/hatred.json"
    if not path.exists():
        return 0
    roles = load_json(ROOT / "src/roles.json") + load_json(ROOT / "src/fabled.json")
    # 中文化后仍可通过角色 ID 和原 hatred 名称的清洗形式对应。
    role_ids = {normalized(role.get("id", "")): role.get("id", "") for role in roles}
    jinxes = zh.get("jinxes", {})
    data = load_json(path)
    count = 0
    for first in data:
        first_id = role_ids.get(normalized(first.get("id", "")), normalized(first.get("id", "")))
        for item in first.get("hatred", []):
            second_id = role_ids.get(normalized(item.get("id", "")), normalized(item.get("id", "")))
            candidates = [f"{first_id}-{second_id}", f"{second_id}-{first_id}"]
            for key in candidates:
                if key in jinxes:
                    item["reason"] = jinxes[key]
                    count += 1
                    break
    save_json(path, data)
    return count


UI_REPLACEMENTS: dict[str, dict[str, str]] = {
    "public/index.html": {
        '<html lang="en">': '<html lang="zh-CN">',
        "Blood on the Clocktower Town Square": "染·钟楼谜团在线魔典",
        "A free, virtual Blood on the Clocktower Town Square and Grimoire to help you run (online) games both as a storyteller and player. Batteries included!": "可供说书人和玩家在线使用的染·钟楼谜团虚拟城镇广场与魔典。",
        "botc, blood, clocktower, storyteller, townsquare, grimoire, voting,town square, english, blood on the clocktower, character, tokens, reminder, free": "染钟楼谜团,钟楼,在线魔典,说书人,玩家,投票,角色,提示标记",
    },
    "src/components/Menu.vue": {
        ">Grimoire<": ">魔典<",
        ">Hide<": ">隐藏魔典<",
        ">Show<": ">显示魔典<",
        ">Switch to Night<": ">切换至夜晚<",
        ">Switch to Day<": ">切换至白天<",
        "Night order": "夜间顺序",
        "Zoom": "缩放",
        "Background image": "背景图片",
        "Show Custom Images": "显示自定义图片",
        "Disable Animations": "禁用动画",
        "Mute Sounds": "静音",
        'session.isSpectator ? "Playing" : "Hosting"': 'session.isSpectator ? "玩家模式" : "说书人模式"',
        "Live Session": "在线房间",
        "Host (Storyteller)": "创建房间（说书人）",
        "Join (Player)": "加入房间（玩家）",
        'session.isSpectator ? "host" : "players"': 'session.isSpectator ? "说书人" : "玩家"',
        "Delay to ": "网络延迟：",
        "Copy player link": "复制玩家链接",
        "Send Characters": "发送角色",
        "Vote history": "投票记录",
        "Leave Session": "离开房间",
        ">Players<": ">玩家<",
        ">Add<": ">添加玩家<",
        "Randomize": "随机座次",
        "Remove all": "全部移除",
        ">Characters<": ">角色<",
        "Select Edition": "选择剧本",
        "Choose & Assign": "选择并分配角色",
        "Add Fabled": "添加传奇角色",
        ">Help<": ">帮助<",
        "Reference Sheet": "角色参考表",
        "Night Order Sheet": "夜间顺序表",
        "Game State JSON": "游戏状态 JSON",
        "Join Discord": "加入 Discord",
        "Source code": "源代码",
        "Enter custom background URL": "请输入自定义背景图片地址",
        "Enter a channel number / name for your session": "请输入要创建的房间名称或编号",
        "Do you want to distribute assigned characters to all SEATED players?": "是否将已分配的角色发送给所有已占座玩家？",
        "Are you sure you want to allow custom images? A malicious script file author might track your IP address this way.": "确定允许加载自定义图片吗？不可信的剧本文件可能借此获取你的网络地址。",
        "Enter the channel number / name of the session you want to join": "请输入要加入的房间名称或编号",
        "Are you sure you want to leave the active live game?": "确定离开当前在线房间吗？",
        "Player name": "玩家名称",
        "Are you sure you want to randomize seatings?": "确定随机排列座次吗？",
        "Are you sure you want to remove all players?": "确定移除全部玩家吗？",
        "Are you sure you want to remove all player roles?": "确定清除全部玩家角色吗？",
    },
    "src/components/Player.vue": {
        'title="Hand UP"': 'title="举手"',
        'title="Hand DOWN"': 'title="放下手"',
        'title="Cancel"': 'title="取消"',
        'title="Swap seats with this player"': 'title="与该玩家交换座位"',
        'title="Move player to this seat"': 'title="将玩家移动到该座位"',
        'title="Nominate this player"': 'title="提名该玩家"',
        'title="Ghost vote"': 'title="幽灵票"',
        "Change Pronouns": "修改称谓",
        'icon="user-edit" />Rename': 'icon="user-edit" />修改名称',
        "Move player": "移动玩家",
        "Swap seats": "交换座位",
        "              Remove": "              移除玩家",
        "Empty seat": "清空座位",
        "Nomination": "发起提名",
        "Claim seat": "占据座位",
        "Vacate seat": "离开座位",
        "Seat occupied": "座位已被占用",
        "Player pronouns": "玩家称谓",
        "Player name": "玩家名称",
    },
    "src/components/TownSquare.vue": {
        "Other characters": "其他角色",
        "Demon bluffs": "恶魔伪装",
        ">Fabled<": ">传奇角色<",
    },
    "src/components/TownInfo.vue": {
        "Please add more players!": "请添加更多玩家！",
        '"by " + edition.author': '"作者：" + edition.author',
        "Night phase": "夜晚阶段",
    },
    "src/components/Vote.vue": {
        " nominated": " 提名了",
        "in favor": "人赞成",
        "(majority is {{ Math.ceil(alive / 2) }})": "（多数票为 {{ Math.ceil(alive / 2) }}）",
        "(majority is {{ Math.ceil(players.length / 2) }})": "（多数票为 {{ Math.ceil(players.length / 2) }}）",
        "Time per player:": "每位玩家投票时间：",
        "            Countdown": "            倒计时",
        'session.lockedVote ? "Restart" : "Start"': 'session.lockedVote ? "重新开始" : "开始"',
        'voteTimer ? "Pause" : "Resume"': 'voteTimer ? "暂停" : "继续"',
        ">Reset<": ">重置<",
        ">Close<": ">关闭<",
        "Mark for execution": "标记为即将被处决",
        "Clear mark": "清除处决标记",
        " seconds between votes": " 秒后轮到下一票",
        "Hand DOWN": "放下手",
        "Hand UP": "举手",
        "Please claim a seat to vote.": "请先占据一个座位再投票。",
        ">GO<": ">开始<",
    },
    "src/components/modals/EditionModal.vue": {
        "Select an edition:": "选择剧本：",
        "Custom Script / Characters": "自定义剧本或角色",
        "Load custom script / characters": "加载自定义剧本或角色",
        "To play with a custom script, you need to select the characters you want\n      to play with in the official": "使用自定义剧本时，请先在官方",
        ">Script Tool<": ">剧本工具<",
        "and then upload the generated \"custom-list.json\" either directly here or\n      provide a URL to such a hosted JSON file.": "中选择角色并导出 JSON 文件，然后在此上传文件，或者输入该 JSON 文件的网址。",
        "To play with custom characters, please read": "使用自定义角色前，请阅读",
        ">the documentation<": ">自定义角色说明<",
        "on how to write a custom character definition file.": "了解角色定义文件的格式。",
        "Only load custom JSON files from sources that you trust!": "只加载来自可信来源的 JSON 文件！",
        "Some popular custom scripts:": "部分常用自定义剧本：",
        "Upload JSON": "上传 JSON",
        'icon="link" /> Enter URL': 'icon="link" /> 输入网址',
        "Use JSON from Clipboard": "读取剪贴板 JSON",
        'icon="undo" /> Back': 'icon="undo" /> 返回',
        "Error reading custom script: ": "读取自定义剧本失败：",
        "Enter URL to a custom-script.json file": "请输入自定义剧本 JSON 文件的网址",
        "Error loading custom script: ": "加载自定义剧本失败：",
    },
    "src/components/modals/FabledModal.vue": {
        "Choose a fabled character to add to the game": "选择要加入游戏的传奇角色",
    },
    "src/components/modals/GameStateModal.vue": {
        "Current Game State": "当前游戏状态",
        "Copy JSON": "复制 JSON",
        "Load State": "载入状态",
        "Unable to parse JSON: ": "无法解析 JSON：",
    },
    "src/components/modals/NightOrderModal.vue": {
        'title="Show Character Reference"': 'title="显示角色参考表"',
        'edition.name || "Custom Script"': 'edition.name || "自定义剧本"',
        "First Night": "首个夜晚",
        "Other Nights": "其他夜晚",
        'name: "Minion info"': 'name: "爪牙信息"',
        'name: "Demon info & bluffs"': 'name: "恶魔信息与伪装角色"',
        '"characters not in play."': '"个不在场的善良角色。"',
    },
    "src/components/modals/ReferenceModal.vue": {
        'title="Show Night Order"': 'title="显示夜间顺序"',
        'edition.name || "Custom Script"': 'edition.name || "自定义剧本"',
        ">Jinxed<": ">相克规则<",
    },
    "src/components/modals/ReminderModal.vue": {
        "Choose a reminder token:": "选择提示标记：",
        'name: "Good"': 'name: "善良"',
        'name: "Evil"': 'name: "邪恶"',
        'name: "Custom note"': 'name: "自定义备注"',
        "Add a custom reminder note": "输入自定义提示文字",
    },
    "src/components/modals/RoleModal.vue": {
        "Edition Roles": "当前剧本角色",
        "Other Travelers": "其他旅行者",
    },
    "src/components/modals/RolesModal.vue": {
        "Select the characters for {{ nonTravelers }} players:": "为 {{ nonTravelers }} 名玩家选择角色：",
        "Warning: there are characters selected that modify the game setup! The\n        randomizer does not account for these characters.": "警告：已选择会改变游戏配置的角色，随机分配不会自动处理这些配置变化。",
        "Allow duplicate characters": "允许重复角色",
        "Assign {{ selectedRoles }} characters randomly": "随机分配 {{ selectedRoles }} 个角色",
        "Shuffle characters": "重新随机选择角色",
    },
    "src/components/modals/ReminderModal.vue": {
        "Choose a reminder token:": "选择提示标记：",
        'name: "Good"': 'name: "善良"',
        'name: "Evil"': 'name: "邪恶"',
        'name: "Custom note"': 'name: "自定义备注"',
        "Add a custom reminder note": "输入自定义提示文字",
    },
    "src/components/modals/VoteHistoryModal.vue": {
        'title="Clear vote history"': 'title="清空投票记录"',
        ">Vote history<": ">投票记录<",
        "Accessible to players": "允许玩家查看",
        "Clear for everyone": "为所有人清空",
        ">Time<": ">时间<",
        ">Nominator<": ">提名者<",
        ">Nominee<": ">被提名者<",
        ">Type<": ">类型<",
        ">Votes<": ">票数<",
        ">Majority<": ">多数票<",
        "Voters": "投票玩家",
    },
    "src/store/modules/session.js": {
        'type: isExile ? "Exile" : "Execution"': 'type: isExile ? "流放" : "处决"',
    },
    "src/store/persistence.js": {
        '`Blood on the Clocktower ${\n      isPublic ? "Town Square" : "Grimoire"\n    }`': '`染·钟楼谜团${isPublic ? "城镇广场" : "魔典"}`',
    },
}


def translate_intro() -> None:
    path = ROOT / "src/components/Intro.vue"
    content = read(path)
    start = content.find("<template>")
    end = content.find("</template>")
    if start < 0 or end < 0:
        return
    new_template = '''<template>
  <div class="intro">
    <img src="static/apple-icon.png" alt="" class="logo" />
    <div>
      欢迎使用非官方的<b>染·钟楼谜团在线城镇广场与魔典</b>。<br />
      请点击右上角的
      <span class="button" @click="toggleMenu">
        <font-awesome-icon icon="cog" /> 菜单
      </span>
      添加玩家，也可以按 <b>[A]</b> 快速添加。玩家可按 <b>[J]</b> 加入在线房间。
      <div class="footer">
        本项目基于 GPL-3.0 开源项目 townsquare 修改，与游戏权利方无隶属关系。
        “Blood on the Clocktower”及相关商标归其权利人所有。
      </div>
    </div>
  </div>
</template>'''
    content = content[:start] + new_template + content[end + len("</template>"):]
    write(path, content)


def apply_ui_translations() -> tuple[int, list[str]]:
    replacements_done = 0
    misses: list[str] = []
    translate_intro()
    for relative, mapping in UI_REPLACEMENTS.items():
        path = ROOT / relative
        if not path.exists():
            misses.append(f"{relative}（文件不存在）")
            continue
        content = read(path)
        for old, new in mapping.items():
            if old in content:
                count = content.count(old)
                content = content.replace(old, new)
                replacements_done += count
            else:
                # 部分文字可能已被翻译或项目版本略有变化，仅记录，不中止。
                misses.append(f"{relative}: {old[:50]}")
        write(path, content)

    # 修正页面元信息与少量跨行字符串。
    public_index = ROOT / "public/index.html"
    if public_index.exists():
        content = read(public_index)
        content = content.replace('lang="en-EN"', 'lang="zh-CN"')
        content = re.sub(
            r'<meta name="description" content="[^"]*">',
            '<meta name="description" content="可供说书人和玩家在线使用的染·钟楼谜团虚拟城镇广场与魔典。">',
            content,
        )
        content = content.replace(
            '<meta name="language" content="English">',
            '<meta name="language" content="Simplified Chinese">',
        )
        content = re.sub(
            r'<meta property="og:description" content="[^"]*"/>',
            '<meta property="og:description" content="可供说书人和玩家在线使用的染·钟楼谜团虚拟城镇广场与魔典。"/>',
            content,
        )
        write(public_index, content)

    persistence = ROOT / "src/store/persistence.js"
    if persistence.exists():
        content = read(persistence)
        content = re.sub(
            r'`Blood on the Clocktower \${\s*isPublic \? "Town Square" : "Grimoire"\s*}`',
            '`染·钟楼谜团${isPublic ? "城镇广场" : "魔典"}`',
            content,
            flags=re.MULTILINE,
        )
        write(persistence, content)

    # 中文字体与移动端可读性
    app = ROOT / "src/App.vue"
    content = read(app)
    content = content.replace(
        'font-family: "Roboto Condensed", sans-serif;',
        'font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;',
    )
    write(app, content)
    token = ROOT / "src/components/Token.vue"
    content = read(token)
    content = content.replace(
        'font-family: "Papyrus", serif;',
        'font-family: "STKaiti", "KaiTi", "Microsoft YaHei", serif;',
    )
    write(token, content)
    return replacements_done, misses


def run_core_installer() -> None:
    if not CORE_INSTALLER.exists():
        raise RuntimeError("缺少 install_render_reactions_core.py，请完整解压工具包。")
    spec = importlib.util.spec_from_file_location("reaction_core", CORE_INSTALLER)
    if spec is None or spec.loader is None:
        raise RuntimeError("无法加载互动功能安装器。")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    result = module.main()
    if result not in (0, None):
        raise RuntimeError("送花、砸蛋或 Render 配置安装失败。")


def finalize_render_config() -> None:
    render_yaml = ROOT / "render.yaml"
    if render_yaml.exists():
        content = read(render_yaml).replace(
            "name: clocktower-reactions", "name: clocktower-cn-reactions"
        )
        write(render_yaml, content)
    package_path = ROOT / "package.json"
    package = load_json(package_path)
    package_name = package.get("name", "townsquare")
    if not package_name.endswith("-cn-reactions"):
        package["name"] = package_name + "-cn-reactions"
    package["private"] = True
    save_json(package_path, package)
    # 旧 GitHub Pages 域名文件会干扰部分部署方式。
    cname = ROOT / "CNAME"
    if cname.exists():
        cname.unlink()
    old_pages_workflow = ROOT / ".github/workflows/deploy.yml"
    if old_pages_workflow.exists():
        old_pages_workflow.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="将 bra1n/townsquare 转换为简体中文版，并加入送花、砸蛋及 Render 部署。"
    )
    parser.add_argument(
        "--offline-dir",
        type=Path,
        help="包含 en.json 与 zh_Hans.json 的离线翻译目录",
    )
    parser.add_argument("--refresh", action="store_true", help="强制重新下载翻译")
    args = parser.parse_args()

    missing = [str(path.relative_to(ROOT)) for path in REQUIRED if not path.exists()]
    if missing:
        print("安装失败：当前目录不是完整的 townsquare 项目根目录。", file=sys.stderr)
        print("缺少：" + "、".join(missing), file=sys.stderr)
        return 1

    package = load_json(ROOT / "package.json")
    print(f"检测到项目：{package.get('name', 'townsquare')} {package.get('version', '')}")

    relevant_paths = [ROOT / rel for rel in UI_REPLACEMENTS]
    relevant_paths += [
        ROOT / "src/components/Intro.vue",
        ROOT / "src/components/Token.vue",
        ROOT / "src/roles.json",
        ROOT / "src/fabled.json",
        ROOT / "src/editions.json",
        ROOT / "src/hatred.json",
        ROOT / "package.json",
        ROOT / "CNAME",
    ]
    backup_dir = backup(relevant_paths)
    print("中文化备份位置：" + str(backup_dir.relative_to(ROOT)))

    try:
        en, zh = obtain_translations(args.offline_dir, args.refresh)
        reminder_lookup = build_reminder_lookup(en, zh)
        roles_ok, roles_missing = translate_roles_file(
            ROOT / "src/roles.json", zh, reminder_lookup
        )
        fabled_ok, fabled_missing = translate_roles_file(
            ROOT / "src/fabled.json", zh, reminder_lookup
        )
        translate_editions(zh)
        jinx_count = translate_hatred(zh)
        ui_count, misses = apply_ui_translations()
        run_core_installer()
        finalize_render_config()
    except Exception as exc:
        print("\n安装失败：" + str(exc), file=sys.stderr)
        print("可从备份目录恢复：" + str(backup_dir), file=sys.stderr)
        return 1

    report = {
        "roles_translated": roles_ok,
        "roles_missing": roles_missing,
        "fabled_translated": fabled_ok,
        "fabled_missing": fabled_missing,
        "jinxes_translated": jinx_count,
        "ui_replacements": ui_count,
        "ui_optional_misses": misses,
        "translation_source": ZH_URL,
    }
    save_json(ROOT / "CN_INSTALL_REPORT.json", report)

    print("\n安装完成：")
    print(f"- 已翻译角色：{roles_ok}，缺少官方翻译：{roles_missing}")
    print(f"- 已翻译传奇角色：{fabled_ok}，缺少官方翻译：{fabled_missing}")
    print(f"- 已翻译相克规则：{jinx_count}")
    print(f"- 已替换界面文本：{ui_count} 处")
    print("- 已加入 🌹送花、🥚砸蛋、全房间同步与 Render 配置")
    print("- 详细报告：CN_INSTALL_REPORT.json")
    print("\n接下来依次运行：")
    print("npm ci")
    print("npm run build")
    print("npm start")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
